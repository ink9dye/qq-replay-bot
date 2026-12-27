package com.moecard.watch.query.net

import com.moecard.watch.net.AuthException
import kotlinx.coroutines.*
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import okhttp3.*
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.*
import java.net.URLDecoder
import java.util.concurrent.TimeUnit
import kotlin.coroutines.resumeWithException

internal val statNames=setOf("deck","opponent","series","opponent_series","row","column")
internal fun JSONObject.list(key:String):List<Any> = when(val v=opt(key)){
    null-> emptyList()
    is JSONArray -> List(v.length()){v.get(it)}
    else -> listOf(v)
}
internal fun JSONObject.objects(key:String)=list(key).filterIsInstance<JSONObject>()
internal fun JSONObject.sub(vararg fields:String)=JSONObject().also { obj->
    fields.forEach { if(has(it))obj.put(it,get(it)) }
}
internal fun statsRequest(base:String,path:String,params:JSONObject):Request {
    val url=base.trimEnd('/')+"/query-api/stats/"+path
    val builder=url.toHttpUrl().newBuilder()
    val zip=path=="recordings/zip"
    val fields=if(zip)JSONObject(params.toString()).apply {remove("limit");remove("offset")} else params
    for(k in fields.keys()) {
        val values=fields.list(k)
        require(values.isNotEmpty()){"选项不能为空"}
        values.forEach { v->
            val raw=if(k in statNames && v!==JSONObject.NULL) JSONObject.quote(v.toString()) else v.toString()
            builder.addQueryParameter(k,raw)
        }
    }
    val query=builder.build()
    if(!zip && !(path=="card-report" && query.toString().length>6000))return Request.Builder().url(query).build()
    val bytes=fields.toString().toByteArray()
    require(bytes.size<=65536 && (zip || (query.encodedQuery?.length?:0)<=32768)){"请求过长，请减少筛选条件"}
    return Request.Builder().url(url).post(bytes.toRequestBody("application/json; charset=utf-8".toMediaType())).build()
}
internal fun trustedZip(base:String,url:String):Boolean = runCatching {
    val a=base.toHttpUrl()
    val b=url.toHttpUrl()
    a.isHttps && b.isHttps && a.host==b.host && a.port==b.port &&
        b.username.isEmpty() && b.password.isEmpty() && b.fragment==null &&
        b.encodedPath.matches(Regex("/query-api/stats/zip/[A-Za-z0-9._-]+")) &&
        !b.queryParameter("sig").isNullOrBlank() && !b.queryParameter("exp").isNullOrBlank()
}.getOrDefault(false)

internal class StatsFailure(val status:Int,val reason:String,msg:String):Exception(msg)
internal fun retrySeconds(status:Int,code:String,attempt:Int,header:String?):Long? {
    val max=when {
        status==429 -> 5
        status==503 && code in setOf("resource_busy","query_busy") -> 24
        status==503 && code=="statistics_unavailable" -> 2
        else->0
    }
    if(attempt>=max)return null
    return header?.toLongOrNull()?.coerceAtLeast(1L) ?: (3L+attempt).coerceAtMost(9L)
}
internal fun Throwable.statsText()=when(this){
    is StatsFailure,is IllegalArgumentException,is AuthException -> message.orEmpty()
    is java.net.SocketTimeoutException -> "网络等待超时，请稍后重试"
    is IOException -> "网络或文件读写失败，请检查连接与剩余空间"
    else -> "返回数据不完整，请稍后重试"
}

@OptIn(ExperimentalCoroutinesApi::class)
private suspend fun Call.awaitResponse():Response=suspendCancellableCoroutine { cont->
    cont.invokeOnCancellation {cancel()}
    enqueue(object: Callback {
        override fun onFailure(call:Call,e:IOException){cont.resumeWithException(e)}
        override fun onResponse(call:Call,response:Response){cont.resume(response){response.close()}}
    })
}

internal class NativeStatsApi(
    private val base:String,trust:Boolean,
    private val client:OkHttpClient=QueryHttp.client(trust).newBuilder()
        .followRedirects(false).readTimeout(90,TimeUnit.SECONDS).retryOnConnectionFailure(false).build(),
    private val access:()->String?=QuerySession::currentAccessToken,
    private val refresh:(String)->Unit
) {
    companion object {
        private val gate=Mutex()
        private val times=java.util.ArrayDeque<Long>()
        private val downloadGate=Mutex()
    }
    private suspend fun throttle(note:(String)->Unit) {
        while(true) {
            val now=System.nanoTime()/1000000
            while(times.isNotEmpty() && now-times.first>=60000) times.removeFirst()
            if(times.size<30){times.addLast(now);return}
            val wait=60001-(now-times.first)
            note("请求较多，等待 "+(wait/1000+1)+" 秒")
            delay(wait)
        }
    }
    private suspend fun <T> execute(req:Request,note:(String)->Unit,consume:suspend (Response)->T):T =
        withContext(Dispatchers.IO) {
            gate.withLock {
                var attempt=0
                var refreshed=false
                while(true) {
                    ensureActive()
                    throttle(note)
                    val token=access() ?: throw AuthException("请重新登录")
                    val call=client.newCall(req.newBuilder().header("Authorization","Bearer "+token).build())
                    val res=call.awaitResponse()
                    val status=res.code
                    if(res.isSuccessful) return@withLock res.use { consume(it) }
                    val retry=res.header("Retry-After")
                    val e=res.use { runCatching{JSONObject(it.peekBody(16384).string())}.getOrNull() ?: JSONObject() }
                    if(status==401) {
                        if(refreshed){if(access()==token)QuerySession.expire();throw AuthException("登录已失效")}
                        refresh(token);refreshed=true;continue
                    }
                    val code=e.optString("error")
                    val wait=retrySeconds(status,code,attempt++,retry)
                    if(wait!=null) {
                        val pos=e.optInt("queue_position",-1)
                        val info=when {
                            status==429 -> "请求受限"
                            pos==0 -> "服务端计算中"
                            pos>0 -> "正在排队 · 第 "+pos+" 位"
                            else -> "服务繁忙"
                        }
                        note(info+"，"+wait+" 秒后重试")
                        delay(wait*1000)
                        continue
                    }
                    val msg=when {
                        status==403 -> "当前账号没有此功能权限"
                        status==404 -> "样本或文件已失效，请重新查询"
                        code=="empty_scope" -> "没有可打包的录像"
                        code=="too_many" -> "超出打包上限："+(mapOf("files" to "文件数","views" to "视角数","bytes" to "字节数")[e.optString("dimension")]?:"数量")+" "+e.optLong("limit")+"，请缩小范围"
                        status==413 -> "条件过多，请缩小范围"
                        code=="query_timeout" -> "统计计算超时，已停止轮询，请缩小条件"
                        code=="civil_snapshot_unavailable" -> "榜单快照尚不可用"
                        status==429 || status==503 -> "服务暂忙，请稍后手动重试"
                        else -> e.optString("message").takeIf{it.isNotBlank() && !it.contains("://")}?.take(120) ?: "查询失败（HTTP "+status+"）"
                    }
                    throw StatsFailure(status,code,msg)
                }
                @Suppress("UNREACHABLE_CODE") error("unreachable")
            }
        }
    suspend fun json(path:String,params:JSONObject=JSONObject(),note:(String)->Unit={}):JSONObject =
        execute(statsRequest(base,path,params),note){res->
            val type=res.header("Content-Type").orEmpty()
            if(!type.contains("json",true))throw StatsFailure(res.code,"format","服务返回的不是 JSON，请稍后重试")
            val root=JSONObject(res.body!!.string())
            if(!root.optBoolean("ok") || root.optJSONObject("data")==null)
                throw StatsFailure(res.code,"missing","统计响应缺少数据")
            root
        }

    suspend fun replay(player:String,digest:String,file:File,note:(String)->Unit):String {
        require(digest.matches(Regex("[0-9a-f]{64}")) && player.isNotBlank()){"无效的录像来源"}
        val req=statsRequest(base,"sample/"+digest+"/file",JSONObject().put("player",player))
        return execute(req,note){res->
            val disposition=res.header("Content-Disposition").orEmpty()
            val encoded=Regex("""(?i)filename\*=UTF-8''([^;]+)""").find(disposition)?.groupValues?.get(1)
            val name=if(encoded!=null) URLDecoder.decode(encoded.replace("+","%2B"),"UTF-8")
                else Regex("""(?i)filename="?([^";]+)""").find(disposition)?.groupValues?.get(1)
            require(res.header("Content-Type").orEmpty().let{!it.contains("json")&&!it.contains("text/")}){"录像响应无效"}
            stream(res,file,false,0,0,note)
            require(file.length()>0){"录像为空"}
            val safe=name.orEmpty().substringAfterLast('/').substringAfterLast('\\').replace(Regex("""[\p{Cntrl}:*?"<>|]"""),"_").take(160)
            safe.takeIf{it.endsWith(".yrp",true)} ?: ("replay-"+digest.take(12)+".yrp")
        }
    }
    private suspend fun stream(r:Response,f:File,append:Boolean,start:Long,total:Long,note:(String)->Unit) {
        var size=start
        var last=0L
        r.body!!.byteStream().use { input -> FileOutputStream(f,append).use { out ->
            val buf=ByteArray(32768)
            while(true){
                currentCoroutineContext().ensureActive()
                val n=input.read(buf)
                if(n<0)break
                size+=n
                require(total<=0 || size<=total){"下载大小与服务端不符"}
                out.write(buf,0,n)
                if(total>0 && size-last>65536){note("下载中 "+size*100/total+"%");last=size}
            }
        }}
    }

    suspend fun zip(params:JSONObject,file:File,note:(String)->Unit):Int = withContext(Dispatchers.IO) {
        downloadGate.withLock {
            var etag:String?=null
            var fresh=true
            var info=JSONObject()
            for(attempt in 0..4){
                if(fresh){
                    note("正在准备全部匹配录像")
                    info=json("recordings/zip",params,note).getJSONObject("data")
                    fresh=false
                }
                val url=info.getString("url")
                val total=info.getLong("bytes")
                require(trustedZip(base,url) && total in 1L..67108864L){"下载地址或文件大小无效"}
                val offset=file.length()
                val request=Request.Builder().url(url)
                if(offset>0){
                    request.header("Range","bytes="+offset+"-")
                    etag?.let {request.header("If-Range",it)}
                }
                try {
                    client.newCall(request.build()).awaitResponse().use { r ->
                        when(r.code){
                            403,404,416 -> {
                                if(r.code==416 && offset==total)return@withLock info.optInt("files")
                                file.delete();etag=null;fresh=true
                            }
                            200,206 -> {
                                val partial=r.code==206
                                if(partial) {
                                    val match=Regex("""bytes (\d+)-(\d+)/(\d+)""").matchEntire(r.header("Content-Range").orEmpty())?.groupValues
                                    require(match!=null && match[1].toLong()==offset && match[2].toLong() in offset until total && match[3].toLong()==total &&
                                        (etag==null || r.header("ETag")==etag)){"续传位置或版本不一致"}
                                }
                                etag=r.header("ETag")
                                stream(r,file,partial,if(partial)offset else 0,total,note)
                                if(file.length()==total) return@withLock info.optInt("files")
                            }
                            else -> throw StatsFailure(r.code,"zip","下载失败，请稍后重试")
                        }
                    }
                } catch(e:IOException){if(attempt==4)throw e}
                note("下载中断，正在恢复");delay(2000)
            }
            throw IOException("incomplete")
        }
    }
}
