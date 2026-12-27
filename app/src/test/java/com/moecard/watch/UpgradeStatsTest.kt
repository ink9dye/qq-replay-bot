package com.moecard.watch.ui

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class UpgradeStatsTest {
    private fun release(tag:String, pre:Boolean=false, file:String="app-debug.apk")=JSONObject()
        .put("tag_name",tag).put("prerelease",pre).put("assets",JSONArray().put(JSONObject()
            .put("name",file).put("size",18253787).put("browser_download_url",
                "https://github.com/ink9dye/qq-replay-bot/releases/download/"+tag+"/"+file)))
    @Test fun selectStableAndroidOnly() {
        val items=JSONArray().put(release("v3.0",true)).put(release("v2.5.0")).put(release("v2.10.1"))
            .put(release("v4.0",file="server.zip")).put(release("v4.1").put("draft",true))
        assertEquals("v2.10.1",selectUpdate(items,"2.4.0")!!.version)
        assertNull(selectUpdate(items,"2.10.1"))
    }
    @Test fun skipUnsignedAndUnknownTags() {
        assertNull(selectUpdate(JSONArray().put(release("nightly")).put(release("v9.0",file="app-unsigned.apk")),"2.4.0"))
        assertEquals(versionKey("v2.0"),versionKey("2.0.0"))
        assertTrue(versionKey("android-v2.5.0")>versionKey("2.4.0"))
    }
    @Test fun fallbackUsesSameReleaseOnly() {
        val path="/ink9dye/qq-replay-bot/releases/download/v2.5/app-debug.apk"
        val html="<a href=\""+path+"\"></a><a href=\"/other/release.apk\">"
        assertEquals(listOf(path),publicApkPaths(html,"v2.5"))
        assertTrue(publicApkPaths(html,"v3.0").isEmpty())
    }
}
