package com.moecard.watch.ui.query

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import com.moecard.watch.net.AuthException
import com.moecard.watch.query.model.DeckThumbs
import com.moecard.watch.query.model.RosterData
import com.moecard.watch.query.model.RosterPerson
import com.moecard.watch.query.net.QuerySession
import com.moecard.watch.ui.theme.Brand
import com.moecard.watch.query.net.*
import androidx.compose.material3.TextButton
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext


/** 前百玩家：第 1 名主卡 + 2、3 名并排 + 4 名以后紧凑列表；可按卡组筛选。 */
class RosterViewModel : ViewModel() {
    val state = MutableStateFlow<UiState>(UiState.Loading)

    sealed interface UiState {
        object Loading : UiState
        data class Ready(
            val data: RosterData, val deckImages: Map<String,Long>,
            val official: Boolean, val note: String, val updating: Boolean = false
        ) : UiState
        data class Failed(val message: String) : UiState
    }

    private var task: Job? = null

    init { reload() }

    fun reload() {
        if (task?.isActive == true) return
        val previous = state.value as? UiState.Ready
        state.value = previous?.copy(updating = true) ?: UiState.Loading
        val api = QuerySession.api()
        task = viewModelScope.launch {
            try {
                val result = loadRoster(
                    primary = { withContext(Dispatchers.IO) { api.homeRoster() } },
                    backup = { withContext(Dispatchers.IO) { MoeCardApi().standings() } },
                    preview = { state.value = it.ready(true) }
                )
                state.value = result.ready(false)
            } catch (e: CancellationException) {
                throw e
            } catch (e: AuthException) {
                QuerySession.expire()
            } catch (e: Exception) {
                state.value = previous?.copy(note = "刷新失败，保留上次结果", updating = false)
                    ?: UiState.Failed(e.message ?: "榜单暂不可用")
            }
        }
    }

    private fun HomeRoster.ready(updating: Boolean) = UiState.Ready(
        data, images, official, if (updating) "正在获取构筑…" else note, updating
    )
}

@Composable
fun RosterScreen(onOpenPlayer: (String) -> Unit) {
    val vm: RosterViewModel = viewModel(key = "roster:" + QuerySession.server + ":" + QuerySession.session.value?.identity)
    val state by vm.state.collectAsStateWithLifecycle()
    // null = 全部；否则只看这个卡组（含前三名）
    var deckFilter by rememberSaveable((state as? RosterViewModel.UiState.Ready)?.official) { mutableStateOf<String?>(null) }

    when (val s = state) {
        RosterViewModel.UiState.Loading -> LoadingView("正在拉取前百榜单…")
        is RosterViewModel.UiState.Failed -> ErrorView(s.message) { vm.reload() }
        is RosterViewModel.UiState.Ready -> {
            val data = s.data
            if (data.people.isEmpty()) {
                EmptyView("榜单为空")
                return
            }
            val people = data.people.sortedBy { if (it.rank > 0) it.rank else Int.MAX_VALUE }
            val ctx = LocalContext.current
            val thumb: (RosterPerson) -> Long? = { p -> thumbCodeFor(ctx, p, s.deckImages) }
            val chips = remember(data) { deckChips(data) }
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(bottom = 16.dp),
            ) {
                item(key = "summary") {
                    Row(
                        Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(
                                if (s.official) "萌卡官方排名 · " + data.people.size + " 人"
                                else "${data.people.size} 人 · 覆盖 ${data.covered}/${data.current} · 未识别 ${data.unidentified}",
                                style = MaterialTheme.typography.labelLarge
                            )
                            if (s.note.isNotBlank()) Text(s.note,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        TextButton({ vm.reload() }, enabled = !s.updating) {
                            Text(if (s.updating) "刷新中" else if (s.official) "重试构筑" else "刷新")
                        }
                    }
                }
                if (deckFilter == null && !s.official) {
                    people.firstOrNull()?.let { lead ->
                        item(key = "lead") {
                            LeadTile(lead, thumb(lead), onClick = { onOpenPlayer(lead.player) })
                        }
                    }
                    val pair = people.drop(1).take(2)
                    if (pair.isNotEmpty()) {
                        item(key = "pair") {
                            Column(Modifier.fillMaxWidth()) {
                            Row(
                                Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                            ) {
                                pair.forEach { p ->
                                    MiniTile(p, thumb(p), Modifier.weight(1f), onClick = { onOpenPlayer(p.player) })
                                }
                                if (pair.size == 1) Spacer(Modifier.weight(1f))
                            }
                            Spacer(Modifier.height(14.dp))
                            }
                        }
                    }
                }
                if (chips.isNotEmpty()) {
                    item(key = "chips") {
                        Column(Modifier.fillMaxWidth()) {
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .horizontalScroll(rememberScrollState())
                                .padding(horizontal = 16.dp),
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            FilterPill("全部", deckFilter == null) { deckFilter = null }
                            chips.forEach { name ->
                                FilterPill(name, deckFilter == name) {
                                    deckFilter = if (deckFilter == name) null else name
                                }
                            }
                        }
                        Spacer(Modifier.height(10.dp))
                        }
                    }
                }
                val rows = if (s.official) people else if (deckFilter == null) people.drop(3) else people.filter { it.deckType == deckFilter }
                if (rows.isEmpty()) {
                    item(key = "none") {
                        Text(
                            if (deckFilter == null) "前三名以外暂无玩家" else "榜单里没有人用这个卡组",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.outline,
                            modifier = Modifier.padding(24.dp),
                        )
                    }
                } else {
                    items(rows, key = { "row-" + it.player }) { p ->
                        val first = p == rows.first()
                        val last = p == rows.last()
                        CompactRow(
                            p = p,
                            thumbCode = thumb(p),
                            official = s.official,
                            first = first,
                            last = last,
                            onClick = { onOpenPlayer(p.player) },
                        )
                    }
                }
            }
        }
    }
}

/** 代表卡：优先用饼图同款（服务端 image），没有再走本地映射。 */
private fun thumbCodeFor(ctx: Context, p: RosterPerson, deckImages: Map<String, Long>): Long? {
    val deckName = p.deckType
    return deckName?.let { deckImages[it] } ?: DeckThumbs.codeFor(ctx, deckName, p.series)
}

/** 筛选用的卡组：按榜单里的人数取前 8 个。 */
private fun deckChips(data: RosterData): List<String> {
    val fromDist = data.deckDistribution.sortedByDescending { it.players }.map { it.name }
    val names = fromDist.ifEmpty {
        data.people.mapNotNull { it.deckType }.groupingBy { it }.eachCount()
            .entries.sortedByDescending { it.value }.map { it.key }
    }
    return names.filter { it.isNotBlank() }.distinct().take(8)
}

@Composable
private fun Artwork(code: Long?, label: String?, height: Dp, modifier: Modifier = Modifier) {
    if (code != null) {
        ArtworkImage(code = code, modifier = modifier.fillMaxWidth().height(height))
    } else {
        // 没有卡组映射 / 未观测：浅色块兜底
        Box(
            modifier = modifier
                .fillMaxWidth()
                .height(height)
                .background(Brush.verticalGradient(listOf(Color(0xFFDDE3EE), Color(0xFFEEF1F6)))),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                label ?: "未观测",
                style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.outline,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(horizontal = 8.dp),
            )
        }
    }
}

@Composable
private fun RankBadge(rank: Int, strong: Boolean, modifier: Modifier = Modifier) {
    Surface(
        color = if (strong) Brand.Amber else Brand.AmberSoft,
        shape = RoundedCornerShape(8.dp),
        modifier = modifier,
    ) {
        Text(
            "#$rank",
            style = MaterialTheme.typography.labelLarge,
            fontWeight = FontWeight.Bold,
            color = if (strong) Color(0xFF3B2600) else Brand.AmberInk,
            modifier = Modifier.padding(horizontal = 9.dp, vertical = 2.dp),
        )
    }
}

/** 第 1 名：大卡图 + 名字 + 大号 DP。 */
@Composable
private fun LeadTile(p: RosterPerson, thumbCode: Long?, onClick: () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(start = 16.dp, end = 16.dp, bottom = 10.dp)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surface)
            .clickable(onClick = onClick),
    ) {
        Box {
            Artwork(thumbCode, p.deckType, 150.dp)
            RankBadge(p.rank, strong = true, modifier = Modifier.padding(12.dp))
        }
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp),
            verticalAlignment = Alignment.Bottom,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    p.player,
                    style = MaterialTheme.typography.titleLarge,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    p.deckType ?: "未观测",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Spacer(Modifier.width(10.dp))
            Column(horizontalAlignment = Alignment.End) {
                Text(
                    fmtPoints(p.points),
                    style = MaterialTheme.typography.headlineSmall,
                )
                Text("DP", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.outline)
            }
        }
    }
}

/** 第 2、3 名：并排的小卡。 */
@Composable
private fun MiniTile(p: RosterPerson, thumbCode: Long?, modifier: Modifier, onClick: () -> Unit) {
    Column(
        modifier
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surface)
            .clickable(onClick = onClick),
    ) {
        Box {
            Artwork(thumbCode, p.deckType, 78.dp)
            RankBadge(p.rank, strong = false, modifier = Modifier.padding(8.dp))
        }
        Column(Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 8.dp)) {
            Text(
                p.player,
                style = MaterialTheme.typography.titleSmall,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    p.deckType ?: "未观测",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.outline,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f),
                )
                Spacer(Modifier.width(6.dp))
                Text(
                    fmtPoints(p.points),
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }
    }
}

/** 4 名以后：一行一人，白色分组卡片里用细线分隔。 */
@Composable
private fun CompactRow(
    p: RosterPerson,
    thumbCode: Long?,
    official: Boolean,
    first: Boolean,
    last: Boolean,
    onClick: () -> Unit,
) {
    val shape = RoundedCornerShape(
        topStart = if (first) 14.dp else 0.dp,
        topEnd = if (first) 14.dp else 0.dp,
        bottomStart = if (last) 14.dp else 0.dp,
        bottomEnd = if (last) 14.dp else 0.dp,
    )
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp)
            .clip(shape)
            .background(MaterialTheme.colorScheme.surface)
            .clickable(onClick = onClick),
    ) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 9.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                if (p.rank > 0) "${p.rank}" else "—",
                style = MaterialTheme.typography.labelLarge,
                color = if (p.rank in 1..3) Brand.AmberInk else MaterialTheme.colorScheme.outline,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier.widthIn(min = 24.dp),
            )
            Spacer(Modifier.width(8.dp))
            if (!official) Box(Modifier.size(width = 44.dp, height = 40.dp).clip(RoundedCornerShape(8.dp))) {
                Artwork(thumbCode, null, 40.dp)
            }
            Spacer(Modifier.width(11.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    p.player,
                    style = MaterialTheme.typography.bodyLarge,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                if (!official) Text(
                    p.deckType ?: "未观测",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.outline,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Spacer(Modifier.width(8.dp))
            Text(
                fmtPoints(p.points),
                style = MaterialTheme.typography.titleSmall,
            )
        }
        if (!last) HorizontalDivider(color = Brand.Line2, modifier = Modifier.padding(start = 12.dp))
    }
}

@Composable
private fun FilterPill(label: String, selected: Boolean, onClick: () -> Unit) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = if (selected) Brand.Ink else MaterialTheme.colorScheme.surface,
        border = if (selected) null else androidx.compose.foundation.BorderStroke(1.dp, Brand.Line),
        modifier = Modifier
            .widthIn(max = 180.dp)
            .clip(RoundedCornerShape(16.dp))
            .clickable(onClick = onClick),
    ) {
        Text(
            label,
            style = MaterialTheme.typography.labelLarge,
            color = if (selected) Color.White else MaterialTheme.colorScheme.onSurfaceVariant,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
        )
    }
}

private fun fmtPoints(v: Double): String =
    if (v == v.toLong().toDouble()) v.toLong().toString() else String.format("%.1f", v)
