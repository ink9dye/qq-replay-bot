package com.moecard.watch.ui.query

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.moecard.watch.query.net.*
import org.json.JSONObject
import java.time.Instant
import java.time.format.DateTimeFormatter
import java.util.Locale

internal fun JSONObject.text(key:String,empty:String="—")=if(isNull(key))empty else optString(key).ifBlank{empty}
internal fun nameOf(v:Any?)=if(v==null || v===JSONObject.NULL)"未识别" else v.toString()
private fun num(n:Double)=String.format(Locale.ROOT,"%.1f",n)
internal fun JSONObject.pct(k:String="percentage"):String {
    val v=optDouble(k,Double.NaN)
    return if(v.isFinite())num(v)+"%" else "—"
}
private fun JSONObject.record()=text("wins")+"胜 "+text("losses")+"负"+(if(has("draws"))" "+text("draws")+"平" else "")
private fun timeLabel(t:Long)=if(t<=0)"未知" else DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm").format(Instant.ofEpochSecond(t).atOffset(china))
private fun JSONObject.interval():String{
    val a=optJSONArray("interval")?:return "—"
    val lo=a.optDouble(0);val hi=a.optDouble(1)
    return if(lo.isFinite() && hi.isFinite())num(100*lo)+"% – "+num(100*hi)+"%" else "—"
}
internal fun reportCsv(data:JSONObject):String=buildString {
    append("\uFEFF卡号,卡名,组合,人数,小局数,胜,负,平,胜率%,反向胜率%,差值pp,区间下限,区间上限,样本占比%\r\n")
    for(r in data.objects("rows")){
        val ci=r.optJSONArray("interval")
        val fields=listOf(r.opt("code"),r.opt("name"),r.optBoolean("is_combo"),r.opt("people"),r.opt("games"),
            r.opt("wins"),r.opt("losses"),r.opt("draws"),r.opt("rate"),r.optJSONObject("other")?.opt("percentage"),
            r.opt("difference"),ci?.opt(0),ci?.opt(1),r.opt("sample_percentage"))
        append(fields.joinToString(","){v->
            val text=if(v==null||v===JSONObject.NULL)"" else v.toString()
            val guard=if(v is String && text.trimStart().firstOrNull() in setOf('=','+','-','@'))"'" else ""
            "\""+guard+text.replace("\"","\"\"")+"\""
        });append("\r\n")
    }
}

@Composable internal fun SnapshotInfo(page:StatPage,root:JSONObject,d:JSONObject) {
    val meta=root.optJSONObject("meta")?:JSONObject()
    val rank=d.optJSONObject("rank_scope")
    val cache=mapOf("fresh" to "最新","precomputed" to "预计算","refreshing" to "后台更新中","stale" to "旧快照").getOrDefault(meta.optString("state"),"")
    val t=d.optLong("generated_at").takeIf{it>0} ?: meta.optLong("saved_at")
    val p=page.params
    Column(verticalArrangement=Arrangement.spacedBy(4.dp)){
        if(p.has("self_range")){
            fun scope(k:String)=when(val s=p.optString(k)){"all"->"不限";else->"前"+s}
            Text("我方 "+scope("self_range")+"  ·  对手 "+scope("opponent_range"),fontWeight=FontWeight.SemiBold)
            val summary=buildList {
                for(k in listOf("deck","row","opponent","column"))if(p.has(k))add(p.list(k).joinToString("、"){nameOf(it)})
                if(p.has("start")||p.has("end"))add(p.text("start","不限").substringBefore('T')+" 至 "+p.text("end","不限").substringBefore('T'))
                if(p.has("metric"))add(mapOf("opening" to "起手","drawn" to "抽到后","used" to "使用后","carried" to "投入后")[p.optString("metric")].orEmpty())
                if(p.has("player"))add(p.text("player"))
            }
            if(summary.isNotEmpty())Hint(summary.joinToString("  ·  "))
        }
        if(page.route=="matrix-cell")Hint("当前单格 · "+when(p.optString("first")){"first"->"先攻";"second"->"后攻";else->"全部先后攻"})
        if(t>0 || cache!="") Hint(listOf(cache,"数据时间 "+timeLabel(t)).filter{it!=""}.joinToString(" · "))
        val pending=rank?.optInt("pending_rank_players")?:d.optInt("pending_rank_players")
        if(pending>0 || rank?.optBoolean("complete",true)==false)Text("排名未完全核验 · 待核 "+(if(pending>0)pending.toString() else "未知")+" 人",color=MaterialTheme.colorScheme.error)
        if(d.optJSONObject("roster")?.optBoolean("stale")==true)Hint("当前名单已过期，使用最近快照")
        for(n in d.list("notes"))Hint(n.toString())
    }
}

@Composable private fun Block(title:String,badge:String="",open:(()->Unit)?=null,body:@Composable ColumnScope.()->Unit){
    Surface(modifier=Modifier.fillMaxWidth().then(if(open!=null)Modifier.clickable{open()} else Modifier),
        shape=MaterialTheme.shapes.medium,color=MaterialTheme.colorScheme.surface,tonalElevation=2.dp){
        Column(Modifier.padding(14.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
            Row(verticalAlignment=Alignment.CenterVertically){
                Text(title,Modifier.weight(1f),fontWeight=FontWeight.SemiBold)
                Text(badge,color=MaterialTheme.colorScheme.primary,style=MaterialTheme.typography.titleMedium)
                if(open!=null)Text("  ›",color=MaterialTheme.colorScheme.primary)
            }
            body()
        }
    }
}
internal fun LazyListScope.cardRows(d:JSONObject,route:String,canOpen:Boolean,open:(JSONObject)->Unit){
    val rows=d.objects("rows")
    item{
        Hint("显示 "+rows.size+" / "+d.text("total",rows.size.toString())+" 行"+if(d.optBoolean("truncated"))" · 已截断，CSV 仅包含显示行" else "")
        if(rows.isEmpty())EmptyView("没有达到条件的卡片，试试降低样本门槛")
    }
    items(rows){r->
        val combo=r.optBoolean("is_combo")
        val extra=route==EXTRA
        val pct=r.pct(if(extra)"win_rate" else "rate")
        Block((if(combo)"组合 · " else "")+r.text("name"),pct,
            if(!combo && canOpen && r.optLong("code")>0){{open(r)}}else null){
            if(!combo)Hint("#"+r.text("code"))
            if(extra){
                Text("携带 "+r.text("carry_players")+" 人 · "+r.pct("carry_rate")+"　出场 "+r.pct("appearance_rate"))
                Hint("出场 "+r.text("appear_games")+" 局 · "+r.record()+" · 右上为出场胜率")
            } else {
                val diff=r.optDouble("difference",Double.NaN)
                val delta=if(diff.isFinite())(if(diff>0)"+" else "")+num(diff)+" pp" else "—"
                Text(r.text("people")+" 人 · "+r.text("games")+" 局 · "+r.record())
                Text("反向 "+(r.optJSONObject("other")?.pct()?:"—")+"　差值 "+delta)
                Hint("95% 区间 "+r.interval()+" · 样本占比 "+r.pct("sample_percentage"))
            }
        }
    }
}
internal fun LazyListScope.metricsRows(d:JSONObject){
    val inv=d.optJSONObject("investment")
    val metrics=d.optJSONObject("metrics")
    val rates=mapOf("scope_win_rate" to "所选对局胜率","carried_win_rate" to "投入后胜率","draw_rate" to "抽到率",
        "drawn_win_rate" to "抽到后胜率","not_drawn_win_rate" to "未抽到胜率","used_win_rate" to "使用后胜率",
        "not_used_win_rate" to "未使用胜率","appearance_rate" to "出场率","appeared_win_rate" to "出场后胜率")
    item {Text("按局统计",style=MaterialTheme.typography.titleMedium)
        Hint((metrics?.text("player_samples")?:"—")+" 个视角 · "+(metrics?.text("small_games")?:"—")+" 个唯一小局")}
    for((k,label)in rates){
        val m=metrics?.optJSONObject(k)?:continue
        item {Block(label,m.pct()){
            Hint("有效 "+m.text("numerator")+"/"+m.text("denominator")+" · 未知 "+m.text("unknown_samples"))
            Text("先攻 "+(d.optJSONObject("first")?.optJSONObject(k)?.pct()?:"—")+"　后攻 "+(d.optJSONObject("second")?.optJSONObject(k)?.pct()?:"—"))
        }}
    }
    item{Text("前百构筑 · 按人投入",style=MaterialTheme.typography.titleMedium)}
    for((k,title)in parts+("total" to "合计")){
        val p=inv?.optJSONObject("partitions")?.optJSONObject(k)?:continue
        item{Block(title,(if(p.optBoolean("lower_bound"))"至少 " else "")+p.pct()){
            Hint("确认 "+p.text("confirmed_players")+"/"+p.text("population")+" 人 · 未投入 "+p.text("confirmed_absent_players")+" · 未知 "+p.text("unknown_players"))
            val b=p.optJSONObject("bins")?:p.optJSONObject("recorded_bins")
            if(b!=null)Text("1 张 "+b.text("1")+" 人　2 张 "+b.text("2")+" 人　3+ 张 "+b.text("3")+" 人")
        }}
    }
    val opponents=d.optJSONObject("matchups")?.objects("rows").orEmpty()
    if(opponents.isNotEmpty())item{Text("前百对阵 · 使用或出场后",style=MaterialTheme.typography.titleMedium)}
    items(opponents){o->Block(o.text("deck_type"),o.pct("rate")){
        Hint(o.record()+" · "+o.interval()+if(o.optBoolean("low_sample"))" · 样本少" else "")
    }}
    val groups=inv?.objects("by_deck").orEmpty()
    if(groups.isNotEmpty())item{Text("按卡组投入",style=MaterialTheme.typography.titleMedium)}
    items(groups){g->Block(g.text("deck_type","未识别"),g.text("players")+" 人"){
        for((k,label) in parts+("total" to "合计")){
            val p=g.optJSONObject("partitions")?.optJSONObject(k)?:continue
            Hint(label+" · "+p.text("confirmed_players")+" 人 · "+p.pct()+" · 未知 "+p.text("unknown_players"))
        }
    }}
}
private fun LazyListScope.samples(rows:List<JSONObject>,open:(JSONObject)->Unit){
    items(rows){s->
        val seat=when(s.optString("first_player")){"1"->"先攻";"0"->"后攻";else->"先后攻未知"}
        Block(s.text("recording_title",s.text("player")+" vs "+s.text("opponent")),outcomes[s.optString("outcome")]?:"未知",{open(s)}){
            Hint(s.text("player")+" · "+s.text("deck_type","未识别")+" · "+seat)
            Hint(timeLabel(s.optLong("recorded_at")))
        }
    }
}
internal fun LazyListScope.recordingRows(d:JSONObject,open:(JSONObject)->Unit){
    val rows=d.objects("samples")
    item {
        Block(d.text("matched",d.text("total"))+" 个视角",d.text("unique_recordings")+" 份录像"){
            d.optJSONObject("metrics")?.let{Text(it.record())}
            val reasons=d.optJSONObject("filter_reasons")
            mapOf("opponent_evidence_missing" to "缺少对手记录","draw_process_incomplete" to "抽卡过程不完整",
                "initial_evidence_missing" to "缺少起手","card_fact_missing" to "缺少用卡记录","self_evidence_missing" to "缺少我方记录").forEach{(k,l)->
                val n=reasons?.optInt(k)?:0
                if(n>0)Hint(l+" · "+n+" 局")
            }
        }
        if(rows.isEmpty())EmptyView("当前条件没有录像")
    }
    samples(rows,open)
}
internal fun LazyListScope.sampleRows(d:JSONObject){
    val s=d.optJSONObject("source")?:JSONObject()
    item{Block(d.text("recording_title",d.optJSONObject("person")?.text("deck_type")?:"小局"),outcomes[s.optString("outcome")]?:"未知"){
        Hint(timeLabel(s.optLong("recorded_at"))+" · "+when(s.optInt("first_player",-1)){1->"先攻";0->"后攻";else->"先后攻未知"})
    }}
    val cards=d.objects("cards")
    for((k,title)in parts){
        val rows=cards.filter{it.optString("partition")==k}
        val complete=d.optJSONObject("completeness")?.optBoolean(k)==true
        item {Text(title+" · "+if(complete)rows.sumOf{it.optInt("copies")}.toString()+" 张" else "记录不完整",fontWeight=FontWeight.Bold)}
        items(rows){r->Text("×"+r.text("copies")+"　"+r.text("name")+"  #"+r.text("code"))}
    }
}

internal fun LazyListScope.cellRows(d:JSONObject,page:StatPage,canRecord:Boolean,open:(JSONObject)->Unit){
    item {
        var threshold by remember{mutableStateOf(page.params.optString("threshold"))}
        Row(verticalAlignment=Alignment.CenterVertically){
            OutlinedTextField(threshold,{threshold=it},Modifier.weight(1f),label={Text("最低有效样本 %")},singleLine=true)
            TextButton({page.reload(JSONObject(page.params.toString()).put("threshold",threshold.toInt()))},enabled=(threshold.toIntOrNull()?:-1) in 0..100){Text("重算本格")}
        }
        Text(d.text("perspectives")+" 个视角 · "+d.text("small_games")+" 个小局 · 有效 "+d.text("denominator"))
        Text("抽到后胜率较高的卡",style=MaterialTheme.typography.titleMedium)
    }
    val cards=d.objects("cards")
    if(cards.isEmpty())item{Hint("没有达到当前门槛的卡片")}
    items(cards){c->Block(c.text("name"),c.pct("rate")){
        Hint("#"+c.text("code")+" · "+c.text("n")+" 局 · "+c.record()+" · 占比 "+c.pct("sample_percentage"))
    }}
    if(canRecord && d.has("recordings")){
        item{Text("关联录像",style=MaterialTheme.typography.titleMedium)}
        samples(d.objects("recordings"),open)
    }
}

private fun JSONObject.deck(k:String)=opt(k)?:JSONObject.NULL
internal fun LazyListScope.matrixRows(d:JSONObject,p:JSONObject,open:(Any,Any,String)->Unit){
    val cells=d.objects("cells")
    val usage=d.objects("deck_usage").associate{it.deck("deck_type") to it.optInt("players")}
    val pairs=cells.associateBy{it.deck("row") to it.deck("column")}
    val all=(usage.keys+cells.flatMap{listOf(it.deck("row"),it.deck("column"))}).sortedByDescending{usage[it]?:0}
    fun axis(k:String)=if(p.has(k))p.list(k)else all
    val cols=axis("column")
    val rows=axis("row")
    item {
        Block(d.text("perspectives")+" 视角 · "+d.text("small_games")+" 局",d.optJSONObject("total")?.pct()?:"—"){
            Hint("行是我方，列是对手 · 横滑查看更多 · 点胜率查看对阵")
            Hint("有效样本不足 10 局标 *，先后攻任一不足 10 局不显示差值")
        }
    }
    if(cells.isEmpty()){item{EmptyView("当前范围没有对阵记录")};return}
    item {
        var measure by remember{mutableStateOf(when(p.optString("first")){"first"->"first";"second"->"second";else->"metrics"})}
        var byRate by remember{mutableStateOf(false)}
        val horizontal=rememberScrollState()
        if(p.optString("first","all")=="all"){
            Choices(mapOf("metrics" to "总体","first" to "先攻","second" to "后攻","diff" to "先后差"),listOf(measure)){measure=it}
        }else Hint(if(measure=="first")"仅先攻 · 在筛选中更换先后攻" else "仅后攻 · 在筛选中更换先后攻")
        Choices(mapOf("people" to "按人数","rate" to "按对全体胜率"),listOf(if(byRate)"rate" else "people")){byRate=it=="rate"}
        val ordered=remember(measure,byRate){
            if(!byRate)rows else {
                val grouped=cells.groupBy{it.deck("row")}
                rows.sortedByDescending{r->
                    val ms=grouped[r].orEmpty().mapNotNull{it.optJSONObject(if(measure=="diff")"metrics" else measure)}
                    val den=ms.sumOf{it.optLong("denominator")}
                    if(den>0)ms.sumOf{it.optLong("wins")}.toDouble()/den else -1.0
                }
            }
        }
        Row {
            Text("我方 / 对手",Modifier.width(98.dp).padding(4.dp),style=MaterialTheme.typography.labelSmall)
            Row(Modifier.horizontalScroll(horizontal)){
                cols.forEach{Text(nameOf(it),Modifier.width(88.dp).padding(4.dp),maxLines=2,overflow=TextOverflow.Ellipsis,style=MaterialTheme.typography.labelSmall)}
            }
        }
        LazyColumn(Modifier.heightIn(max=440.dp)){
            items(ordered){r->
                Row(verticalAlignment=Alignment.CenterVertically){
                    Text(nameOf(r)+"\n"+(usage[r]?:"—")+"人",Modifier.width(98.dp).padding(3.dp),maxLines=3,style=MaterialTheme.typography.labelSmall)
                    Row(Modifier.horizontalScroll(horizontal)){
                        for(c in cols){
                            val cell=pairs[r to c]
                            val m=cell?.optJSONObject(measure)
                            val diff=measure=="diff"
                            val thin=if(diff)listOf("first","second").any{(cell?.optJSONObject(it)?.optInt("denominator")?:0)<10}
                                else (m?.optInt("denominator")?:0)<10
                            val v=if(diff && thin) Double.NaN else if(diff)(cell?.optJSONObject("first")?.optDouble("percentage")?:Double.NaN)-
                                (cell?.optJSONObject("second")?.optDouble("percentage")?:Double.NaN)
                                else m?.optDouble("percentage")?:Double.NaN
                            val bg=when{
                                !v.isFinite()->Color(0xffeef0f4)
                                thin -> Color(0xfff7f1dc)
                                v>if(diff)0.0 else 50.0->Color(0xffcdeee0)
                                else->Color(0xffffe4dc)
                            }
                            Box(Modifier.size(88.dp,56.dp).padding(1.dp).background(bg,MaterialTheme.shapes.small)
                                .clickable(enabled=cell!=null){open(r,c,when(measure){"first","second"->measure;else->p.optString("first","all")})},contentAlignment=Alignment.Center){
                                Text(if(!v.isFinite())"—" else num(v)+(if(thin)"*" else "")+(if(diff)" pp" else "%\n"+m?.text("denominator")+" 局"),
                                    style=MaterialTheme.typography.labelMedium,color=Color(0xff142440))
                            }
                        }
                    }
                }
            }
        }
    }
}
