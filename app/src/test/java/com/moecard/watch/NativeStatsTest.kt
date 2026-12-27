package com.moecard.watch.ui.query

import com.moecard.watch.query.net.*
import com.moecard.watch.query.model.parseIdentity
import kotlinx.coroutines.*
import okhttp3.*
import okhttp3.ResponseBody.Companion.toResponseBody
import okio.Buffer
import org.json.JSONObject
import org.json.JSONArray
import org.junit.Assert.*
import org.junit.Test
import java.io.File

class NativeStatsTest {
    private val base="https://test.invalid:8443"
    private val url=base+"/query-api/stats/zip/42?exp=500&sig=abc%2B1"
    private fun body(r:Request)=JSONObject(Buffer().apply{r.body!!.writeTo(this)}.readUtf8())
    private fun request(route:String,vararg fields:Pair<String,String>)=
        statsRequest(base,route,filters(route,defaults(route)+fields))
    @Test fun encodedNamesAndLiteralPlayer(){
        val r=request(RECORD,"deck" to "相剑,烙印,未识别","player" to "A B+C","first" to "None,1")
        assertEquals(listOf("\"相剑\"","\"烙印\"","null"),r.url.queryParameterValues("deck"))
        assertEquals("A B+C",r.url.queryParameter("player"))
        assertTrue(r.url.encodedQuery!!.contains("A%20B%2BC"))
        assertEquals(listOf("None","1"),r.url.queryParameterValues("first"))
    }
    @Test fun explicitEmptyGroups(){
        val r=request(RECORD,"outcome" to "","phase" to "","first" to "")
        for(k in listOf("outcome","phase","first")){
            assertNull(r.url.queryParameter(k));assertEquals("1",r.url.queryParameter(k+"_none"))
        }
        assertNull(r.url.queryParameter("card"))
    }
    @Test fun zipSameConditionsNoPagination(){
        val args=filters(RECORD,defaults(RECORD)+mapOf("mode" to "used","card" to "14558127","not_card" to "23434538",
            "opponent_card" to "27204311","phase" to "main_second","outcome" to "win","opponent" to "相剑"))
        val r=statsRequest(base,"recordings/zip",args.put("offset",150).put("limit",50))
        val json=body(r)
        assertNull(r.url.query)
        assertEquals("POST",r.method)
        assertFalse(json.has("offset")||json.has("limit"))
        assertEquals("相剑",json.getJSONArray("opponent").getString(0))
        assertEquals(23434538L,json.getJSONArray("not_card").getLong(0))
        assertTrue(json.similar(args.sub(*args.keys().asSequence().filter{it!="offset"&&it!="limit"}.toList().toTypedArray())))
    }
    @Test fun openingCardsAndCombos(){
        val r=request(REPORT,"code" to "14558127，23434538","combo" to "14558127,23434538;1,2","exclude" to "27204311")
        assertEquals(listOf("14558127","23434538"),r.url.queryParameterValues("code"))
        assertEquals(listOf("14558127,23434538","1,2"),r.url.queryParameterValues("combo"))
        assertEquals("opening",r.url.queryParameter("metric"))
        assertNull(request(REPORT).url.queryParameter("code"))
        assertThrows(IllegalArgumentException::class.java){request(REPORT,"combo" to "1,1")}
        assertThrows(IllegalArgumentException::class.java){request(REPORT,"code" to "4294967296")}
    }
    @Test fun dateRangeAndRouteLimits(){
        val r=request(MATRIX,"start" to "2026-12-01","end" to "2026-12-02 00:30","row" to "甲","column" to "乙")
        assertEquals("2026-12-01T00:00:00+08:00",r.url.queryParameter("start"))
        assertEquals("0",r.url.queryParameter("samples"))
        assertNull(r.url.queryParameter("deck_match"))
        assertThrows(IllegalArgumentException::class.java){request(MATRIX,"start" to "2026-12-01","end" to "2026-12-01")}
        assertNull(request(EXTRA,"start" to "2026-01-01","series" to "A").url.queryParameter("start"))
    }
    @Test fun longReportPost(){
        val rows=(1..99).joinToString(";"){n->(1..8).joinToString(","){(2000000000+n*10+it).toString()}}
        val r=request(REPORT,"combo" to rows,"deck" to "相剑,未识别")
        assertEquals("POST",r.method)
        assertEquals(99,body(r).getJSONArray("combo").length())
        assertTrue(body(r).getJSONArray("deck").isNull(1))
        assertNull(r.url.query)
    }
    @Test fun nullableRatesAndEscapedCsv(){
        val row=JSONObject().put("name","=A,\"B\"").put("rate",JSONObject.NULL).put("difference",-2)
        assertEquals("—",row.pct("rate"))
        val csv=reportCsv(JSONObject().put("rows",JSONArray().put(row)))
        assertTrue(csv.contains("'=A,\"\"B\"\""))
        assertFalse(csv.contains("null"))
    }
    @Test fun paginationUsesActualLength(){
        val d=JSONObject("""{"recording_filters_version":5,"limited":true,"matched":9904,"samples":[{},{}]}""")
        assertEquals(2002,nextOffset(d,2000))
        assertNull(nextOffset(d.put("limited",false),2000))
        assertNull(nextOffset(d.put("limited",true).put("samples",JSONArray()),0))
    }
    @Test fun validateZipDestination(){
        assertTrue(trustedZip(base,url))
        for(invalid in listOf(url.replace("https","http"),url.replace("8443","443"),url.replace("test.","other."),url.substringBefore("?"),url.replace("/zip/","/admin/")))
            assertFalse(trustedZip(base,invalid))
    }
    @Test fun queueRules(){
        assertEquals(14L,retrySeconds(429,"rate_limited",1,"14"))
        assertNull(retrySeconds(503,"query_timeout",0,"1"))
        assertNull(retrySeconds(503,"civil_snapshot_unavailable",0,null))
        assertNull(retrySeconds(503,"statistics_unavailable",2,null))
        assertNotNull(retrySeconds(503,"query_busy",12,"3"))
        assertNull(retrySeconds(403,"disabled",0,null))
    }
    @Test fun featureVisibility(){
        val root=JSONObject("""{"identity":"A","features":["stats.matrix"]}""")
        assertEquals(setOf("stats.matrix"),parseIdentity(root).features)
        root.remove("features");assertTrue(parseIdentity(root).features.isEmpty())
    }
    private fun response(req:Request,status:Int,body:String)=Response.Builder().request(req).protocol(Protocol.HTTP_1_1)
        .code(status).message("test").header("Content-Type","application/json").body(body.toResponseBody()).build()
    @Test fun authorizationAndRefresh() {
        var token="old"
        val client=OkHttpClient.Builder().addInterceptor { chain->
            val req=chain.request()
            assertEquals("Bearer "+token,req.header("Authorization"))
            if(token=="old")response(req,401,"{}") else response(req,200,"""{"ok":true,"data":{"rows":[]}}""")
        }.build()
        val api=NativeStatsApi(base,false,client,{token}){token="new"}
        runBlocking { assertTrue(api.json(REPORT).getJSONObject("data").has("rows")) }
        assertEquals("new",token)
    }
    @Test fun zipRangeRetryNoBearer(){
        val file=File.createTempFile("stats","zip")
        try {
            val client=OkHttpClient.Builder().addInterceptor {chain->
                val req=chain.request()
                if(req.method=="POST"){
                    assertEquals("Bearer token",req.header("Authorization"))
                    response(req,200,JSONObject().put("ok",true).put("data",JSONObject().put("url",url).put("bytes",6).put("files",1)).toString())
                }else{
                    assertNull(req.header("Authorization"))
                    assertEquals(url,req.url.toString())
                    if(req.header("Range")==null)response(req,200,"abc").newBuilder().header("ETag","tag").build()
                    else {
                        assertEquals("bytes=3-",req.header("Range"));assertEquals("tag",req.header("If-Range"))
                        response(req,206,"def").newBuilder().header("Content-Range","bytes 3-5/6").header("ETag","tag").build()
                    }
                }
            }.build()
            val api=NativeStatsApi(base,false,client,{"token"}){}
            runBlocking{assertEquals(1,api.zip(JSONObject(),file){})}
            assertEquals("abcdef",file.readText())
        }finally{file.delete()}
    }

    @Test fun disabledDoesNotRefreshAndTimeoutStops() {
        var calls=0
        val client=OkHttpClient.Builder().addInterceptor {chain->
            calls++
            if(calls==1)response(chain.request(),403,"""{"ok":false,"error":"disabled"}""")
            else response(chain.request(),503,"""{"ok":false,"error":"query_timeout"}""")
        }.build()
        val api=NativeStatsApi(base,false,client,{"token"}){fail("must not refresh")}
        val a=assertThrows(StatsFailure::class.java){runBlocking{api.json(REPORT)}}
        assertEquals(403,a.status)
        val b=assertThrows(StatsFailure::class.java){runBlocking{api.json(MATRIX)}}
        assertEquals("query_timeout",b.reason)
        assertEquals(2,calls)
    }
    @Test fun queuePreservesParametersAndNulls() {
        var calls=0
        var last=""
        val client=OkHttpClient.Builder().addInterceptor {chain->
            val req=chain.request()
            calls++
            if(calls==1){
                last=req.url.toString()
                response(req,503,"""{"ok":false,"error":"query_busy","queue_position":2}""").newBuilder().header("Retry-After","1").build()
            }else{
                assertEquals(last,req.url.toString())
                response(req,200,"""{"ok":true,"data":{"rows":[{"rate":null}]},"meta":{"state":"stale","saved_at":0}}""")
            }
        }.build()
        var note=""
        val api=NativeStatsApi(base,false,client,{"token"}){}
        val root=runBlocking{api.json(REPORT,filters(REPORT,defaults(REPORT))){note=it}}
        assertTrue(note.contains("2"))
        assertEquals("stale",root.getJSONObject("meta").getString("state"))
        assertEquals("—",root.getJSONObject("data").objects("rows").single().pct("rate"))
        assertEquals(2,calls)
    }
    @Test fun streamYrpWithSanitizedNameAndPlainPlayer() {
        val file=File.createTempFile("sample","yrp")
        try {
            val client=OkHttpClient.Builder().addInterceptor {chain->
                val req=chain.request()
                assertEquals("A B+C",req.url.queryParameter("player"))
                assertEquals("Bearer token",req.header("Authorization"))
                response(req,200,"demo").newBuilder().header("Content-Type","application/octet-stream")
                    .header("Content-Disposition","attachment; filename*=UTF-8''..%2Fsafe.yrp").build()
            }.build()
            val api=NativeStatsApi(base,false,client,{"token"}){}
            val filename=runBlocking{api.replay("A B+C","f".repeat(64),file){}}
            assertEquals("safe.yrp",filename)
            assertEquals("demo",file.readText())
        }finally{file.delete()}
    }
}
