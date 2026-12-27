@file:OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
package com.moecard.watch.ui.query

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.moecard.watch.query.net.*
import org.json.JSONArray
import org.json.JSONObject
import java.time.*
import kotlinx.coroutines.*

internal const val REPORT="card-report"
internal const val RECORD="recordings"
internal const val MATRIX="matrix"
internal const val EXTRA="cards-extra"
internal const val METRICS="card-metrics"
internal val features=mapOf(REPORT to "stats.card_report",RECORD to "stats.recordings",MATRIX to "stats.matrix",EXTRA to "stats.cards_extra")
internal val labels=mapOf(REPORT to "卡报",RECORD to "录像",MATRIX to "矩阵",EXTRA to "额外",METRICS to "单卡详情","matrix-cell" to "对阵详情","sample" to "小局详情")
internal val phases=mapOf("main_first" to "主卡先攻","main_second" to "主卡后攻","side_first" to "换边先攻","side_second" to "换边后攻")
private val ranges=mapOf("100" to "前100","200" to "前200","all" to "不限")
private val seats=mapOf("all" to "全部","first" to "先攻","second" to "后攻")
private val modes=mapOf("opening" to "起手","drawn" to "抽到","used" to "使用")
internal val outcomes=mapOf("win" to "胜","loss" to "负","draw" to "平","unknown" to "未知")
internal val parts=mapOf("main" to "主卡","side" to "Side","extra" to "额外")
internal val china=ZoneOffset.ofHours(8)
internal fun defaults(page:String):Map<String,String> = buildMap {
    put("self_range",if(page==RECORD)"100" else "200")
    put("opponent_range",if(page==RECORD)"all" else "200")
    put("deck_match",if(page==METRICS)"exact" else "contains")
    put("phase",phases.keys.joinToString(","))
    put("seat","all");put("first","all")
    put("threshold","1");put("min","10");put("limit","500")
    put("metric","opening");put("partition",if(page==METRICS)"main" else "auto")
    put("basis","observed");put("sort",if(page==EXTRA)"carry" else "rate")
    if(page==RECORD){
        put("first","1,0,None");put("outcome",outcomes.keys.joinToString(","))
        for(prefix in listOf("","opponent_")){
            put(prefix+"mode","opening");put(prefix+"match","any");put(prefix+"not_match","all")
        }
    }
}

internal fun String.tokens()=split(',', '，','\n').map{it.trim()}.filter{it.isNotEmpty()}.distinct()
private fun String.codes()=tokens().map { it.toLongOrNull()?.takeIf{n->n in 1..4294967295L} ?: throw IllegalArgumentException("请输入有效卡号，多张用逗号分隔") }
private fun date(s:String)=try{ LocalDateTime.parse(s.trim().replace(" ","T").let{if(it.length==10)it+"T00:00" else it}).atOffset(china) }
catch(e:Exception){throw IllegalArgumentException("日期请填 2026-12-01 或 2026-12-01 12:30")}

internal fun filters(page:String,f:Map<String,String>):JSONObject {
    val p=JSONObject()
    fun field(vararg keys:String){for(k in keys)f[k]?.takeIf{it.isNotBlank()}?.let{p.put(k,it.trim())}}
    fun multi(k:String){val a=f[k].orEmpty().tokens();if(a.isEmpty())p.put(k+"_none",1) else p.put(k,JSONArray(a))}
    fun cards(k:String){val a=f[k].orEmpty().codes();require(a.size<=100){"每组最多 100 张卡"};if(a.isNotEmpty())p.put(k,JSONArray(a))}
    fun number(k:String,range:IntRange){val n=f[k]?.toIntOrNull();require(n!=null && n in range){"数值范围应为 "+range};p.put(k,n)}
    field("self_range","opponent_range")
    if(page!=EXTRA){
        val dates=listOf("start","end").map { k-> f[k]?.takeIf{it.isNotBlank()}?.let{date(it).also{d->p.put(k,d.format(java.time.format.DateTimeFormatter.ISO_OFFSET_DATE_TIME))}} }
        if(dates.all{it!=null})require(dates[0]!!.isBefore(dates[1])){"开始时间必须早于结束时间"}
    }
    val names=when(page){
        MATRIX->listOf("row","column")
        EXTRA->listOf("deck","opponent")
        else->listOf("deck","opponent","series","opponent_series")
    }
    names.forEach {k->
        val a=f[k].orEmpty().tokens()
        if(a.isNotEmpty())p.put(k,JSONArray(a.map{if(it=="未识别")JSONObject.NULL else it}))
    }
    if(page!=MATRIX)field("deck_match","deck_no60","opponent_no60")
    if(page in listOf(REPORT,EXTRA,RECORD))multi("phase")
    when(page){
        REPORT->{
            field("seat","sort","metric","partition")
            cards("code");cards("exclude")
            val combos=f["combo"].orEmpty().split(';','；','\n').filter{it.isNotBlank()}.map{
                val a=it.codes();require(a.size in 2..8){"每个组合需 2 至 8 张不同卡片"};a.joinToString(",")
            }.distinct()
            require(combos.size<=99){"最多 99 个组合"}
            if(combos.isNotEmpty())p.put("combo",JSONArray(combos))
            number("min",0..1000000);number("limit",1..500)
            val threshold=f["threshold"]?.toDoubleOrNull()
            require(threshold!=null && threshold in 0.0..100.0){"占比应为 0 至 100"};p.put("threshold",threshold)
        }
        MATRIX->{field("first");p.put("samples",0)}
        RECORD->{
            field("player");multi("outcome");multi("first")
            for(pre in listOf("","opponent_")){
                cards(pre+"card");cards(pre+"not_card")
                field(pre+"mode",pre+"match",pre+"not_match")
            }
        }
        EXTRA->field("seat","sort")
        METRICS->{field("first","partition","basis");p.put("code",f.getValue("code").toLong()).put("full",1).put("matchups",1)}
    }
    return p
}

@Composable internal fun Hint(s:String) {
    Text(s,style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
}
@Composable internal fun Choices(options:Map<String,String>,selected:Collection<String>,set:(String)->Unit) {
    FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp)) {
        options.forEach{ (k,label)-> FilterChip(k in selected,{set(k)},{Text(label)}) }
    }
}

@Composable internal fun FilterSheet(page:String,initial:Map<String,String>,api:NativeStatsApi,
    dismiss:()->Unit,apply:(Map<String,String>,JSONObject)->Unit) {
    val f=remember{mutableStateMapOf<String,String>().apply{putAll(initial)}}
    var error by remember {mutableStateOf("")}
    var picker by remember {mutableStateOf("")}
    fun add(key:String,values:List<String>){
        val sep=if(key=="combo")";" else ","
        val old=if(key=="combo")f[key].orEmpty().split(';') else f[key].orEmpty().tokens()
        f[key]=(old+values).filter{it.isNotBlank()}.distinct().joinToString(sep)
    }
    @Composable fun field(k:String,title:String,pick:Boolean=false) {
        OutlinedTextField(f[k].orEmpty(),{f[k]=it},Modifier.fillMaxWidth(),label={Text(title)},
            trailingIcon=if(pick){{TextButton({picker=k}){Text("选取")}}}else null)
    }
    @Composable fun choose(k:String,title:String,options:Map<String,String>,multi:Boolean=false){
        if(title.isNotEmpty())Hint(title)
        val selected=f[k].orEmpty().tokens()
        Choices(options,selected){v->f[k]=if(!multi)v else (if(v in selected)selected-v else selected+v).joinToString(",")}
    }
    @Composable fun deck(op:Boolean){
        val who=if(op)"对手" else "我方"
        val key=if(page==MATRIX){if(op)"column" else "row"}else if(op)"opponent" else "deck"
        choose(if(op)"opponent_range" else "self_range",who+"排名",ranges)
        field(key,who+"卡组",true)
        if(page!=MATRIX){
            if(page!=EXTRA)field(if(op)"opponent_series" else "series",who+"系列")
            val k=if(op)"opponent_no60" else "deck_no60"
            Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically) {
                Checkbox(f[k]=="1",{f[k]=if(it)"1" else ""});Text("排除"+who+" 60 卡组")
            }
        }
        if(page==RECORD){
            val pre=if(op)"opponent_" else ""
            val matches=mapOf("any" to "任一张","all" to "每张")
            choose(pre+"mode",who+"用卡条件",modes+("not_drawn" to "未抽到"))
            field(pre+"card",who+"卡号",true)
            choose(pre+"match","",matches)
            field(pre+"not_card",who+"整局未抽到的卡号",true)
            choose(pre+"not_match","未抽到组匹配",matches)
        }
        HorizontalDivider()
    }
    Dialog(dismiss,DialogProperties(usePlatformDefaultWidth=false)){
        Surface(Modifier.fillMaxSize()){
            Column(Modifier.systemBarsPadding().imePadding().padding(horizontal=18.dp)){
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
                    TextButton(dismiss){Text("取消")}
                    TextButton({f.clear();f.putAll(defaults(page));initial["code"]?.takeIf{page==METRICS}?.let{f["code"]=it};error=""}){Text("重置")}
                    Button({try{apply(f.toMap(),filters(page,f))}catch(e:Exception){error=e.statsText()}}){Text("应用筛选")}
                }
                if(error.isNotEmpty())Text(error,color=MaterialTheme.colorScheme.error)
                Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
                    Text(labels[page].orEmpty()+"筛选",style=MaterialTheme.typography.titleLarge)
                    Hint("多项用逗号分隔。卡组留空表示不限，输入「未识别」查询未知卡组。")
                    if(page==REPORT){
                        field("code","卡号 · 留空查整表",true)
                        field("combo","同时满足的卡号 · 组间用分号",true)
                        field("exclude","起手排除卡号",true)
                        choose("metric","统计口径",modes+("carried" to "投入"))
                        choose("partition","分区",mapOf("auto" to "自动")+parts)
                        choose("sort","排序",mapOf("people" to "人数","games" to "小局","rate" to "胜率","difference" to "差值","low" to "区间下限","name" to "卡名"))
                        field("threshold","样本占比下限 %");field("min","最少小局数");field("limit","展示行数 1–500")
                    }
                    if(page==RECORD)field("player","玩家名包含")
                    if(page==METRICS){
                        choose("partition","分区",parts)
                        choose("basis","构筑来源",mapOf("observed" to "最新观测","initial" to "确认首局"))
                    }
                    if(page==EXTRA)choose("sort","排序",mapOf("carry" to "携带率","players" to "人数","appearance" to "出场率","win" to "胜率","code" to "卡号"))
                    if(page!=MATRIX)choose("deck_match","卡组匹配",mapOf("contains" to "包含","exact" to "完全一致"))
                    deck(false);deck(true)
                    if(page==RECORD){
                        choose("outcome","胜负",outcomes,true)
                        choose("first","实际先后攻",mapOf("1" to "先攻","0" to "后攻","None" to "未知"),true)
                    }else choose(if(page in listOf(MATRIX,METRICS))"first" else "seat","先后攻",seats)
                    if(page in listOf(REPORT,EXTRA,RECORD))choose("phase","局面 · 全不选表示无结果",phases,true)
                    if(page!=EXTRA){
                        Hint("北京时间 · 开始含、结束不含。日期可加时分，如 2026-12-01 08:30")
                        FlowRow {listOf(0,1,3,7,28).forEach{ n->
                            TextButton({
                                val end=LocalDate.now(china).plusDays(1)
                                f["end"]=if(n==0)"" else end.toString()
                                f["start"]=if(n==0)"" else end.minusDays(n.toLong()).toString()
                            }){Text(when(n){0->"不限";1->"今天";else->"近"+n+"天"})}
                        }}
                        field("start","开始时间");field("end","结束时间")
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }
    }
    if(picker!="")key(picker){
        val deck=picker in statNames
        val isCombo=picker=="combo"
        var q by remember{mutableStateOf("")}
        var active by remember{mutableStateOf("")}
        var result by remember{mutableStateOf(JSONObject())}
        var status by remember{mutableStateOf("加载候选…")}
        var selection by remember{mutableStateOf(emptyMap<String,String>())}
        LaunchedEffect(active){
            result=JSONObject();status="正在获取候选…"
            try{
                val args=JSONObject()
                if(deck)args.put("self_range",f["self_range"]).put("opponent_range",f["opponent_range"]).put("page",if(page==RECORD)"recordings" else "cards")
                if(active.isNotBlank())args.put("q",active)
                val route=if(deck)"deck-options" else if(active.isBlank())"card-options" else "card-search"
                result=api.json(route,args){status=it}.getJSONObject("data");status=""
            }catch(e:CancellationException){throw e}catch(e:Exception){status=e.statsText()}
        }
        AlertDialog(onDismissRequest={picker=""},title={Text(if(deck)"选择卡组" else if(isCombo)"选择同组卡片" else "选择卡片或套餐")},
            text={Column(Modifier.verticalScroll(rememberScrollState())){
                OutlinedTextField(q,{q=it},label={Text(if(deck)"卡组名称" else "卡名或卡号")},singleLine=true)
                Row { TextButton({active=q.trim()}){Text("搜索")};TextButton({q="";active=""}){Text("全部")}}
                if(status!="")Hint(status)
                if(selection.isNotEmpty())Text(selection.values.joinToString("、"))
                if(!deck && !isCombo && status.isBlank())result.objects("presets").forEach { preset ->
                    TextButton({
                        add(picker,preset.objects("cards").map{it.optString("code")})
                        if(picker=="code")add("combo",preset.list("combinations").filterIsInstance<JSONArray>().map{(0 until it.length()).joinToString(","){index->it.getLong(index).toString()}})
                        picker=""
                    }){Text(preset.optString("name")+" · "+preset.objects("cards").size+" 张")}
                }
                val options=remember(result,active){if(deck)result.list(if(picker in listOf("column","opponent"))"opponent" else "deck").map{
                    val s=if(it===JSONObject.NULL)"未识别" else it.toString();s to s
                }else result.objects(if(active.isBlank())"rows" else "cards").map{it.optString("code") to it.optString("name")}}
                val rows=options.asSequence().filter{it.first.contains(q.trim())||it.second.contains(q.trim(),true)}.take(41).toList()
                if(rows.size>40)Hint("展示前 40 项，请输入关键词缩小范围")
                if(rows.isEmpty() && status.isBlank())Hint("暂无匹配候选，可手动填写")
                rows.take(40).forEach{(id,name)->
                    FilterChip(id in selection,{selection=if(id in selection)selection-id else selection+(id to name)},
                        {Text(if(deck)name else name+" · "+id)})
                }
            }},confirmButton={TextButton({
                add(picker,if(isCombo)listOf(selection.keys.joinToString(",")) else selection.keys.toList());picker=""
            },enabled=if(isCombo)selection.size in 2..8 else selection.isNotEmpty()){Text("加入 "+selection.size+" 项")}},
            dismissButton={TextButton({picker=""}){Text("取消")}})
    }
}
