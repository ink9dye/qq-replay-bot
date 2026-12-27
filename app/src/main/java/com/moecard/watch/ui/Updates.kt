package com.moecard.watch.ui

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.net.ConnectivityManager
import android.os.Build
import android.provider.Settings
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import com.moecard.watch.BuildConfig
import kotlinx.coroutines.*
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import java.io.File
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

private const val REPO="ink9dye/qq-replay-bot"
private val http=OkHttpClient.Builder().followSslRedirects(false).callTimeout(180,TimeUnit.SECONDS).build()
internal data class Release(val version:String,val url:String,val size:Long,val digest:String,val notes:String)
internal fun versionKey(name:String):Long {
    val m=Regex("""(?i)(?:android-|usertools-|moecardwatch-)?v?(\d{1,5})\.(\d{1,5})(?:\.(\d{1,5}))?""").matchEntire(name) ?: return -1
    return m.groupValues.drop(1).fold(0L){key,s->key*100000+(s.toLongOrNull()?:0)}
}
internal fun selectUpdate(list:JSONArray,installed:String):Release? {
    val matches=mutableListOf<Release>()
    for(i in 0 until list.length()) {
        val r=list.getJSONObject(i)
        val tag=r.optString("tag_name")
        if(r.optBoolean("draft") || r.optBoolean("prerelease") || versionKey(tag)<=versionKey(installed))continue
        val files=r.optJSONArray("assets") ?: continue
        val candidates=(0 until files.length()).map{files.getJSONObject(it)}.filter {
            val name=it.optString("name").lowercase()
            name.endsWith(".apk") && !name.contains("unsigned") && !name.contains("androidtest") &&
                it.optString("browser_download_url").startsWith("https://github.com/"+REPO+"/releases/download/"+tag+"/") &&
                it.optLong("size") in 1L..157286400L
        }
        val file=candidates.maxByOrNull {
            val name=it.getString("name").lowercase()
            when {name=="moecardwatch-debug.apk" -> 4; "debug" in name -> 3; "universal" in name -> 2; else -> 1}
        } ?: continue
        matches.add(Release(tag,file.getString("browser_download_url"),file.getLong("size"),
            file.optString("digest",""),r.optString("body").take(600)))
    }
    return matches.maxByOrNull {versionKey(it.version)}
}
// GitHub 出口 IP 共享匿名 API 限额。受限时只读公开的正式版页面。
internal fun publicApkPaths(html:String,tag:String):List<String> {
    if(versionKey(tag)<0)return emptyList()
    val prefix="/"+REPO+"/releases/download/"+tag+"/"
    return Regex("""href="([^"]+\.apk)"""").findAll(html).map{it.groupValues[1]}
        .filter{it.startsWith(prefix) && '/' !in it.removePrefix(prefix) && !it.contains("unsigned",true) && !it.contains("androidtest",true)}
        .sortedByDescending{it.contains("debug",true)}.toList()
}
private fun publicLatest():Release? {
    val base="https://github.com/"+REPO+"/releases/"
    val tag=http.newCall(Request.Builder().url(base+"latest").build()).execute().use {
        val dest=it.request.url.toString()
        check(it.isSuccessful && dest.startsWith(base+"tag/")){"GitHub 暂时无法提供版本信息"}
        dest.removePrefix(base+"tag/")
    }
    if(versionKey(tag)<=versionKey(BuildConfig.VERSION_NAME))return null
    val path=http.newCall(Request.Builder().url(base+"expanded_assets/"+tag).build()).execute().use {
        check(it.isSuccessful){"读取 GitHub 附件失败"}
        publicApkPaths(it.body!!.string(),tag).firstOrNull()
    } ?: return null
    return Release(tag,"https://github.com"+path,0,"","来自 GitHub 最新正式版")
}
private fun checkLatest():Release? {
    val req=Request.Builder().url("https://api.github.com/repos/"+REPO+"/releases?per_page=50")
        .header("Accept","application/vnd.github+json").header("User-Agent","MoeCardWatch/"+BuildConfig.VERSION_NAME).build()
    return http.newCall(req).execute().use {
        if(it.code==403 || it.code==429)return publicLatest()
        check(it.isSuccessful) { "无法读取公开发行版（HTTP "+it.code+"）" }
        selectUpdate(JSONArray(it.body!!.string()),BuildConfig.VERSION_NAME)
    }
}
@Suppress("DEPRECATION")
private fun verify(ctx:Context,file:File,release:Release) {
    val pm=ctx.packageManager
    val apk=pm.getPackageArchiveInfo(file.absolutePath,PackageManager.GET_SIGNATURES) ?: error("安装包无法解析")
    val local=pm.getPackageInfo(ctx.packageName,PackageManager.GET_SIGNATURES)
    check(apk.packageName==ctx.packageName && apk.versionCode>local.versionCode &&
        versionKey(apk.versionName.orEmpty())==versionKey(release.version)){"包名或版本不匹配，已停止安装"}
    val old=local.signatures.orEmpty().toSet()
    check(old.isNotEmpty() && apk.signatures.orEmpty().toSet()==old){"签名不匹配，已停止安装"}
}
private fun download(ctx:Context,r:Release,progress:(Int)->Unit):File {
    val dir=File(ctx.cacheDir,"updates").apply{mkdirs()}
    val cached=File(dir,"update.apk")
    if(cached.isFile && r.size==cached.length() && r.digest.startsWith("sha256:")) {
        val hash=MessageDigest.getInstance("SHA-256")
        cached.inputStream().use { input ->
            val buf=ByteArray(65536)
            while(true){val n=input.read(buf);if(n<0)break;hash.update(buf,0,n)}
        }
        if(r.digest=="sha256:"+hash.digest().joinToString(""){"%02x".format(it)}) {
            verify(ctx,cached,r)
            return cached
        }
    }
    val f=File.createTempFile("new-",".apk",dir)
    try {
        http.newCall(Request.Builder().url(r.url).build()).execute().use { response ->
            check(response.isSuccessful){"GitHub 下载失败"}
            val expected=if(r.size>0L)r.size else response.body!!.contentLength()
            check(expected in 1L..157286400L){"安装包大小无效"}
            val md=MessageDigest.getInstance("SHA-256")
            var count=0L
            response.body!!.byteStream().use { input -> f.outputStream().use { out ->
                val buf=ByteArray(65536)
                while(true) {
                    val n=input.read(buf)
                    if(n<0)break
                    count+=n
                    check(count<=expected){"文件大小异常"}
                    md.update(buf,0,n)
                    out.write(buf,0,n)
                    progress((count*100/expected).toInt())
                }
            }}
            check(count==expected){"安装包下载不完整"}
            if(r.digest.startsWith("sha256:"))check(r.digest=="sha256:"+md.digest().joinToString(""){"%02x".format(it)}){"安装包校验失败"}
        }
        verify(ctx,f,r)
        val target=File(dir,"update.apk")
        check(f.renameTo(target)){"保存安装包失败"}
        return target
    } finally { f.delete() }
}
private object UpdateState {
    var manual by mutableIntStateOf(0)
    var checking by mutableStateOf(false)
    var downloading by mutableStateOf(false)
}
@Composable
fun UpdateSettings() {
    val prefs=LocalContext.current.getSharedPreferences("updates",0)
    var auto by remember { mutableStateOf(prefs.getBoolean("auto",true)) }
    Text("应用更新 · "+BuildConfig.VERSION_NAME,style=MaterialTheme.typography.titleMedium)
    Row(Modifier.fillMaxWidth(),verticalAlignment=androidx.compose.ui.Alignment.CenterVertically) {
        Text("启动时检查 GitHub 正式版",Modifier.weight(1f))
        Switch(auto,{auto=it;prefs.edit().putBoolean("auto",it).apply()})
    }
    var autoFetch by remember { mutableStateOf(prefs.getBoolean("fetch",true)) }
    Row(Modifier.fillMaxWidth(),verticalAlignment=androidx.compose.ui.Alignment.CenterVertically) {
        Text("非计费网络自动下载安装包",Modifier.weight(1f))
        Switch(autoFetch,{autoFetch=it;prefs.edit().putBoolean("fetch",it).apply()},enabled=auto)
    }
    OutlinedButton({UpdateState.manual++},enabled=!UpdateState.checking && !UpdateState.downloading) {
        Text(if(UpdateState.downloading)"正在下载更新…" else if(UpdateState.checking)"正在检查…" else "检查更新")
    }
    Spacer(Modifier.height(16.dp))
}
@Composable
fun UpdateHost() {
    val ctx=LocalContext.current
    val prefs=ctx.getSharedPreferences("updates",0)
    val scope=rememberCoroutineScope()
    var release by remember { mutableStateOf<Release?>(null) }
    var msg by remember { mutableStateOf("") }
    var ready by remember { mutableStateOf<File?>(null) }
    var progress by remember { mutableIntStateOf(0) }
    val manual=UpdateState.manual
    var lastManual by androidx.compose.runtime.saveable.rememberSaveable { mutableIntStateOf(0) }
    suspend fun fetch(item:Release) {
        msg="";UpdateState.downloading=true
        try {
            ready=withContext(Dispatchers.IO){download(ctx,item){progress=it}}
            msg="安装包校验通过，确认后打开系统安装界面。"
        } catch(e:CancellationException){throw e}
        catch(e:Exception){msg=if(e is IllegalStateException)e.message.orEmpty() else "下载失败，请检查网络后重试"}
        finally { UpdateState.downloading=false }
    }
    LaunchedEffect(manual) {
        val requested=manual!=lastManual
        lastManual=manual
        if(!requested && (!prefs.getBoolean("auto",true) || System.currentTimeMillis()-prefs.getLong("last",0) in 0L..21600000L))return@LaunchedEffect
        UpdateState.checking=true
        try {
            val found=withContext(Dispatchers.IO){checkLatest()}
            if(found!=null){
                val cm=ctx.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
                if(!requested && prefs.getBoolean("fetch",true) && !cm.isActiveNetworkMetered)fetch(found)
                release=found
            }
            prefs.edit().putLong("last",System.currentTimeMillis()).apply()
            if(release==null && requested)msg="未发现更新的正式版 APK"
        } catch(e:Exception) { if(requested)msg=if(e is IllegalStateException)e.message.orEmpty() else "无法连接 GitHub，请稍后再试" }
        finally {UpdateState.checking=false}
    }
    val r=release
    if(r==null && msg.isEmpty())return
    fun close(){if(!UpdateState.downloading){release=null;msg="";ready=null;progress=0}}
    AlertDialog(onDismissRequest={close()},title={Text(if(r==null)"应用更新" else "发现更新 "+r.version)},
        text={ Column {
            if(r!=null)Text((if(r.size>0)"GitHub · %.1f MB".format(r.size/1048576.0) else "GitHub")+"\n"+r.notes,maxLines=9)
            if(UpdateState.downloading){LinearProgressIndicator(progress={progress/100f});Text("正在下载 "+progress+"%")}
            if(msg.isNotEmpty())Text(msg)
        }},
        dismissButton={if(r!=null && !UpdateState.downloading)TextButton({close()}){Text("稍后")}},
        confirmButton={TextButton(enabled=!UpdateState.downloading,onClick={
            val apk=ready
            when {
                r==null -> close()
                apk==null -> scope.launch { fetch(r) }
                else -> try {
                    if(Build.VERSION.SDK_INT>=26 && !ctx.packageManager.canRequestPackageInstalls()){
                        msg="允许此应用安装后，返回并再次点安装。"
                        ctx.startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,Uri.parse("package:"+ctx.packageName)))
                    } else {
                        val uri=FileProvider.getUriForFile(ctx,ctx.packageName+".fileprovider",apk)
                        ctx.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri,"application/vnd.android.package-archive")
                            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))
                        close()
                    }
                } catch(e:Exception){msg="系统无法打开安装界面，请检查安装权限"}
            }
        }) { Text(when {r==null->"知道了";ready!=null->"安装";else->"下载更新"}) }})
}
