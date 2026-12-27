package com.moecard.watch.ui.query

import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.moecard.watch.query.net.*
import kotlinx.coroutines.*
import org.json.JSONObject
import java.io.File

internal class StatPage(val route:String,initial:Map<String,String> = defaults(route),
                       initialParams:JSONObject=filters(route,initial),val title:String=labels[route].orEmpty()){
    var form by mutableStateOf(initial)
    var params by mutableStateOf(initialParams)
    var root by mutableStateOf<JSONObject?>(null)
    var status by mutableStateOf("")
    var error by mutableStateOf("")
    var serial by mutableIntStateOf(0)
    var list=LazyListState()
    val previous=mutableListOf<Int>()
    var offset by mutableIntStateOf(0)
    fun reload(params:JSONObject=this.params,offset:Int=0){
        if(offset==0)previous.clear()
        this.offset=offset
        this.params=params
        root=null;error="";status="";serial++
        list=LazyListState()
    }
}
internal fun nextOffset(d:JSONObject,offset:Int):Int? {
    val size=d.optJSONArray("samples")?.length()?:0
    return if(size>0 && d.optBoolean("limited",offset+size<d.optInt("matched")) && offset+size<=1000000) offset+size else null
}

@Composable
fun StatsHomeScreen(){
    val api=remember {QuerySession.api().stats()}
    var allowed by remember{mutableStateOf<Set<String>?>(null)}
    var error by remember{mutableStateOf("")}
    var refresh by remember{mutableIntStateOf(0)}
    LaunchedEffect(refresh){
        error=""
        try {allowed=withContext(Dispatchers.IO){QuerySession.api().me().features}}
        catch(e:CancellationException){throw e}
        catch(e:Exception){error=e.statsText()}
    }
    val grants=allowed
    when {
        error!="" -> ErrorView(error){refresh++}
        grants==null -> LoadingView("正在确认统计权限…")
        features.values.none{it in grants} -> ErrorView("该账号暂未开放统计功能"){refresh++}
        else -> key(grants) { Statistics(api,grants){ allowed=grants-it } }
    }
}

@Composable private fun Statistics(api:NativeStatsApi,grants:Set<String>,revoke:(String)->Unit) {
    val tabs=remember {features.filterValues{it in grants}.keys.toList()}
    val homes=remember {tabs.associateWith {StatPage(it)}}
    var tab by remember{mutableStateOf(tabs.first())}
    val stack=remember{mutableStateListOf<StatPage>()}
    val page=stack.lastOrNull()?:homes.getValue(tab)
    val route=page.route
    val context=LocalContext.current
    val scope=rememberCoroutineScope()
    var pending by remember{mutableStateOf<File?>(null)}
    var transfer by remember{mutableStateOf<Job?>(null)}
    var progress by remember{mutableStateOf("")}
    val save=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/octet-stream")) { uri->
        val file=pending
        pending=null
        if(file!=null)transfer=scope.launch {
            try {
                if(uri!=null){
                    progress="正在保存…"
                    withContext(Dispatchers.IO) {
                        val out=context.contentResolver.openOutputStream(uri)?:throw java.io.IOException()
                        out.use{file.inputStream().use{input->input.copyTo(it)}}
                    }
                    Toast.makeText(context,"已保存",Toast.LENGTH_SHORT).show()
                }
            }catch(e:Exception){Toast.makeText(context,"文件保存失败",Toast.LENGTH_LONG).show()}
            finally {file.delete();progress=""}
        }
    }
    fun export(run:suspend (File,(String)->Unit)->String){
        if(transfer?.isActive==true || pending!=null)return
        transfer=scope.launch {
            progress="正在准备下载…"
            var file:File?=null
            try {
                val temp=File.createTempFile("stat-",".part",context.cacheDir)
                file=temp
                val name=run(temp){progress=it}
                ensureActive()
                pending=temp
                save.launch(name)
                file=null
            }catch(e:CancellationException){throw e}
            catch(e:Exception){
                pending=null
                Toast.makeText(context,e.statsText(),Toast.LENGTH_LONG).show()
                if(e is StatsFailure && e.status==403 && e.reason=="disabled")
                    revoke(if(page.route=="sample")"stats.recordings" else "stats.recordings_zip")
            }finally {file?.delete();progress=""}
        }
    }
    var edit by remember(page){mutableStateOf(false)}
    val canRecord="stats.recordings" in grants
    val canExport=canRecord && "stats.recordings_zip" in grants
    fun back(){if(stack.isNotEmpty())stack.removeAt(stack.lastIndex)}
    BackHandler(stack.isNotEmpty()){back()}
    LaunchedEffect(page,page.serial,edit){
        if(edit || page.root!=null)return@LaunchedEffect
        page.status="正在查询…";page.error=""
        try {
            val p=if(route==RECORD)JSONObject(page.params.toString()).put("offset",page.offset).put("limit",50) else page.params
            val result=api.json(route,p){page.status=it}
            val d=result.getJSONObject("data")
            val key=when(route){REPORT,EXTRA->"rows";RECORD->"samples";MATRIX->"cells";else->null}
            if(key!=null && d.optJSONArray(key)==null)throw IllegalArgumentException("返回数据缺少列表，未展示结果")
            if(route==RECORD && (d.optInt("recording_filters_version",5)<4 || d.optInt("card_filters_version",3)<3))
                throw IllegalArgumentException("服务端筛选版本过旧，请更新服务")
            page.root=result
        }catch(e:CancellationException){throw e}
        catch(e:Exception){
            page.error=e.statsText()
            if(e is StatsFailure && e.status==403) revoke(when(route){
                "sample"->"stats.recordings";METRICS->"stats.card_report";else->features.getValue(tab)
            })
        }finally{page.status=""}
    }
    fun detail(row:JSONObject) {
        if(!canRecord)return
        val name=row.text("player","")
        val digest=row.text("digest","")
        if(name.isBlank()||!digest.matches(Regex("[0-9a-f]{64}"))){
            Toast.makeText(context,"没有可用的录像来源",Toast.LENGTH_SHORT).show();return
        }
        stack.add(StatPage("sample",emptyMap(),JSONObject().put("player",name).put("digest",digest),name))
    }
    fun card(row:JSONObject){
        val code=row.optLong("code",0)
        if(code<=0 || "stats.card_report" !in grants)return
        val form=defaults(METRICS).toMutableMap()
        for(k in listOf("self_range","opponent_range","start","end","deck","opponent","series","opponent_series","deck_no60","opponent_no60","deck_match"))
            page.form[k]?.let{form[k]=it}
        form["partition"]=if(tab==EXTRA)"extra" else page.form["partition"]?.takeIf{it in parts} ?: "main"
        form["first"]=page.form["seat"] ?: page.form["first"] ?: "all"
        form["code"]=code.toString()
        stack.add(StatPage(METRICS,form,title=row.text("name",code.toString())))
    }
    val root=page.root
    val d=root?.optJSONObject("data")
    Column(Modifier.fillMaxSize()) {
        if(stack.isEmpty())TabRow(tabs.indexOf(tab)) {
            tabs.forEach {t->Tab(tab==t,{tab=t},text={Text(labels[t].orEmpty())})}
        }else Row(verticalAlignment=Alignment.CenterVertically) {
            TextButton({back()}){Text("‹ 返回")}
            Text(page.title,Modifier.weight(1f),maxLines=1,style=MaterialTheme.typography.titleMedium)
        }
        Row(Modifier.fillMaxWidth().padding(horizontal=12.dp),verticalAlignment=Alignment.CenterVertically,
            horizontalArrangement=Arrangement.spacedBy(8.dp)) {
            if(route in features || route==METRICS) Button({edit=true}){Text("筛选")}
            TextButton({page.reload()}){Text("刷新")}
            Spacer(Modifier.weight(1f))
            if(d!=null)when(route){
                REPORT->OutlinedButton({export{file,_->
                    withContext(Dispatchers.IO){file.writeText(reportCsv(d))}
                    "card-report.csv"
                }},enabled=d.optJSONArray("rows")!!.length()>0){Text("导出 CSV")}
                RECORD->if(canExport)OutlinedButton({
                    val applied=page.params
                    export { file,note->val count=api.zip(applied,file,note);"replays-"+count+".zip"}
                },enabled=d.optInt("matched",d.optInt("total"))>0){Text("全部打包")}
                "sample"->if(canRecord)OutlinedButton({export{file,note->
                    api.replay(page.params.getString("player"),page.params.getString("digest"),file,note)
                }}){Text("下载 YRP")}
                else->Unit
            }
        }
        if(progress!="")Row(Modifier.padding(horizontal=16.dp),verticalAlignment=Alignment.CenterVertically){
            Text(progress,Modifier.weight(1f));TextButton({transfer?.cancel()}){Text("取消")}
        }
        if(page.error.isNotEmpty())ErrorView(page.error){page.reload(offset=page.offset)}
        else if(d==null)LoadingView(page.status)
        else key(page,root){
            LazyColumn(state=page.list,contentPadding=PaddingValues(14.dp,4.dp,14.dp,56.dp),
                verticalArrangement=Arrangement.spacedBy(10.dp)) {
                item { SnapshotInfo(page,root!!,d) }
                when(route){
                    REPORT,EXTRA->cardRows(d,route,"stats.card_report" in grants,::card)
                    METRICS->metricsRows(d)
                    MATRIX->matrixRows(d,page.params){a,b,seat->
                        val params=page.params.sub("first","self_range","opponent_range","start","end")
                            .put("first",seat).put("row",a).put("column",b).put("threshold",10)
                        stack.add(StatPage("matrix-cell",page.form,params,nameOf(a)+" → "+nameOf(b)))
                    }
                    "matrix-cell"->cellRows(d,page,canRecord,::detail)
                    RECORD->{
                        recordingRows(d,::detail)
                        item {
                            val next=nextOffset(d,page.offset)
                            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically){
                                OutlinedButton({page.reload(offset=page.previous.removeAt(page.previous.lastIndex))},enabled=page.previous.isNotEmpty()){Text("上一页")}
                                Text("第 "+(page.previous.size+1)+" 页")
                                OutlinedButton({if(next!=null){page.previous.add(page.offset);page.reload(offset=next)}},enabled=next!=null){Text("下一页")}
                            }
                        }
                    }
                    "sample"->sampleRows(d)
                }
            }
        }
    }
    if(edit)FilterSheet(route,page.form,api,{edit=false}){f,p->page.form=f;page.reload(p);edit=false}
}
