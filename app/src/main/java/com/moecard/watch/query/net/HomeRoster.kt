package com.moecard.watch.query.net

import com.moecard.watch.net.AuthException
import com.moecard.watch.query.model.*
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject

internal data class HomeRoster(
    val data: RosterData,
    val images: Map<String,Long> = emptyMap(),
    val official: Boolean = false,
    val note: String = ""
)

internal class RosterProblem(val reason: String) : RuntimeException(reason)
internal class RosterDenied : RuntimeException("当前账号没有查看榜单的权限")

internal fun readHomeRoster(status: Int, payload: () -> Any?): HomeRoster {
    when (status) {
        401 -> throw AuthException("请重新登录")
        403 -> throw RosterDenied()
        429 -> throw RosterProblem("榜单请求受限（429）")
        in 500..599 -> throw RosterProblem("构筑服务暂不可用（"+status+"）")
    }
    val raw = payload()
    val data = parseRoster(raw)
    if (data.people.isEmpty()) throw RosterProblem("构筑榜单暂缺")
    val pie = (raw as? JSONObject)?.optJSONObject("deck_pie")
    val images = pie?.objects("outer").orEmpty().mapNotNull { d ->
        val name = d.optString("name")
        val id = d.optLong("image")
        if (name.isNotEmpty() && id > 0) name to id else null
    }.toMap()
    return HomeRoster(data, images)
}

/** 与服务端 top100.parse 一样，不把残缺、乱序或重复姓名的数据作为完整排名。 */
internal fun officialStandings(rows: JSONArray): HomeRoster {
    require(rows.length() == 100)
    val names = mutableSetOf<String>()
    var previous = Double.POSITIVE_INFINITY
    val players = List(100) { i ->
        val row = rows.getJSONObject(i)
        val player = row.get("username") as String
        val points = row.getDouble("pt")
        require(player.isNotBlank() && names.add(player))
        require(points in 0.0..1e9 && points <= previous)
        previous = points
        val raw = JSONObject().put("rank",i+1).put("player",player).put("points",points)
        RosterPerson(player,i+1,points,false,null,emptyList(),raw)
    }
    return HomeRoster(RosterData(players,emptyList(),0,100,0),official=true)
}

/** 仅展示公开名次和积分，不把旧构筑或空构筑冒充本次服务端结果。 */
internal suspend fun loadRoster(
    primary: suspend () -> HomeRoster,
    backup: suspend () -> HomeRoster,
    preview: (HomeRoster) -> Unit,
    waitMs: Long = 3500
): HomeRoster = coroutineScope {
    val request = async {
        try { Result.success(primary()) }
        catch (e: CancellationException) { throw e }
        catch (e: Exception) { Result.failure<HomeRoster>(e) }
    }
    val initial = withTimeoutOrNull(waitMs) { request.await() }
    fun checked(result: Result<HomeRoster>?): HomeRoster? {
        when (val e = result?.exceptionOrNull()) {
            is AuthException, is RosterDenied -> throw e
        }
        return result?.getOrNull()
    }
    checked(initial)?.let { return@coroutineScope it }
    val fallback = async {
        try { backup() }
        catch(e: CancellationException) { throw e }
        catch(e: Exception) { null }
    }
    val show = launch {
        val ranking = fallback.await()
        if (ranking != null && !request.isCompleted) preview(ranking)
    }
    val finished = request.await()
    show.cancel()
    checked(finished)?.let {
        fallback.cancel()
        return@coroutineScope it
    }
    val error = (finished.exceptionOrNull() as? RosterProblem)?.reason ?: "暂未取得构筑数据"
    fallback.await()?.copy(note = error + " · 仅显示积分，可从菜单进入统计")
        ?: throw RosterProblem(error + "，萌卡官方排名也暂时无法加载。可从菜单进入统计。")
}
