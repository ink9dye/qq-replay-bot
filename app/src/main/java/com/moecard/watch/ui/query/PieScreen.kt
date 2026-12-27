package com.moecard.watch.ui.query

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import com.moecard.watch.net.AuthException
import com.moecard.watch.query.model.PieCategory
import com.moecard.watch.query.model.PieData
import com.moecard.watch.query.net.QuerySession
import com.moecard.watch.ui.charts.DeckPieChart
import com.moecard.watch.ui.charts.PieChart
import com.moecard.watch.ui.charts.PieLayersLegend
import com.moecard.watch.ui.theme.Brand
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** MC 前百统计饼图（与门户前百快照共源；ROTK 为预留）。 */
class PieViewModel : ViewModel() {
    val state = MutableStateFlow<UiState>(UiState.Loading)

    sealed interface UiState {
        object Loading : UiState
        data class Ready(val data: PieData) : UiState
        data class Failed(val message: String) : UiState
    }

    init {
        reload()
    }

    fun reload() {
        state.value = UiState.Loading
        viewModelScope.launch {
            try {
                val data = withContext(Dispatchers.IO) { QuerySession.api().pie() }
                state.value = UiState.Ready(data)
            } catch (e: AuthException) {
                QuerySession.expire()
            } catch (e: Exception) {
                state.value = UiState.Failed(e.message ?: "加载失败")
            }
        }
    }
}

/** 排行视图的一行：卡组名、人数、代表卡（可能没有）。 */
private data class DeckRank(val name: String, val players: Int, val image: Long?)

private const val RANK_PREVIEW = 12

@Composable
fun PieScreen(onOpenDeck: (String, Int) -> Unit) {
    val vm: PieViewModel = viewModel()
    val state by vm.state.collectAsStateWithLifecycle()
    val scroll = rememberScrollState()
    // 默认看排行；饼图保留为另一种视图（可点扇区）
    var showPie by rememberSaveable { mutableStateOf(false) }
    var expanded by rememberSaveable { mutableStateOf(false) }

    when (val s = state) {
        PieViewModel.UiState.Loading -> LoadingView("正在拉取前百构筑分布…")
        is PieViewModel.UiState.Failed -> ErrorView(s.message) { vm.reload() }
        is PieViewModel.UiState.Ready -> {
            val layers = s.data.pie
            Column(Modifier.fillMaxSize().verticalScroll(scroll).padding(horizontal = 16.dp)) {
                Text(
                    "覆盖 ${s.data.covered}/${s.data.current} 人 · 未识别 ${s.data.unidentified}" +
                        (if (layers != null) " · ${layers.outer.size} 个卡组" else ""),
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.outline,
                )
                Spacer(Modifier.height(10.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    ViewPill("排行", !showPie) { showPie = false }
                    ViewPill("饼图", showPie) { showPie = true }
                }
                Spacer(Modifier.height(12.dp))
                if (showPie) {
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.fillMaxWidth().padding(12.dp)) {
                            if (layers != null && layers.outer.isNotEmpty()) {
                                Text(
                                    "内环 ${layers.inner.size} 类 · 外环 ${layers.outer.size} 个卡组 · 大类门槛 ${layers.threshold} 个卡组",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.outline,
                                )
                                Spacer(Modifier.height(8.dp))
                                DeckPieChart(
                                    layers,
                                    modifier = Modifier.fillMaxWidth(),
                                    onDeckClick = { onOpenDeck(it.name, it.players) },
                                )
                                Spacer(Modifier.height(12.dp))
                                PieLayersLegend(
                                    layers,
                                    onDeckClick = { onOpenDeck(it.name, it.players) },
                                )
                            } else {
                                PieChart(s.data.items, onSliceClick = { slice ->
                                    onOpenDeck(slice.name, slice.count)
                                })
                            }
                        }
                    }
                } else {
                    val ranked = if (layers != null && layers.outer.isNotEmpty()) {
                        layers.outer.sortedByDescending { it.players }.map { DeckRank(it.name, it.players, it.image) }
                    } else {
                        s.data.items.sortedByDescending { it.count }.map { DeckRank(it.name, it.count, null) }
                    }
                    if (ranked.isEmpty()) {
                        EmptyView("暂无构筑分布")
                    } else {
                        val top = ranked.first()
                        val top3 = ranked.take(3).sumOf { it.players }
                        Card(Modifier.fillMaxWidth()) {
                            Column(Modifier.fillMaxWidth().padding(16.dp)) {
                                Text(
                                    "${top.name} 以 ${top.players} 人领跑，前三个卡组占 $top3 席",
                                    style = MaterialTheme.typography.titleMedium,
                                )
                                if (layers != null && layers.inner.any { it.players > 0 }) {
                                    Text(
                                        "按大类",
                                        style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.outline,
                                        modifier = Modifier.padding(top = 4.dp, bottom = 10.dp),
                                    )
                                    CategoryBar(layers.inner)
                                }
                            }
                        }
                        Spacer(Modifier.height(10.dp))
                        Card(Modifier.fillMaxWidth()) {
                            Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)) {
                                val max = top.players.coerceAtLeast(1)
                                val shown = if (expanded) ranked else ranked.take(RANK_PREVIEW)
                                shown.forEachIndexed { i, r ->
                                    RankBarRow(
                                        r = r,
                                        max = max,
                                        highlight = i == 0,
                                        last = i == shown.lastIndex && ranked.size <= RANK_PREVIEW,
                                        onClick = { onOpenDeck(r.name, r.players) },
                                    )
                                }
                                if (ranked.size > RANK_PREVIEW) {
                                    TextButton(
                                        onClick = { expanded = !expanded },
                                        modifier = Modifier.fillMaxWidth(),
                                    ) {
                                        Text(if (expanded) "收起" else "查看全部 ${ranked.size} 个卡组")
                                    }
                                }
                            }
                        }
                        Text(
                            "点卡组查看使用玩家与参考构筑",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.outline,
                            modifier = Modifier.padding(top = 8.dp),
                        )
                    }
                }
                Spacer(Modifier.height(16.dp))
                ReservedCard(
                    "ROTK 饼图",
                    "另一数据源的前百构筑分布。查询接口目前只提供门户（MC）单一数据源。",
                )
                Spacer(Modifier.height(16.dp))
            }
        }
    }
}

@Composable
private fun ViewPill(label: String, selected: Boolean, onClick: () -> Unit) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = if (selected) Brand.Ink else MaterialTheme.colorScheme.surface,
        border = if (selected) null else BorderStroke(1.dp, Brand.Line),
        modifier = Modifier.clip(RoundedCornerShape(16.dp)).clickable(onClick = onClick),
    ) {
        Text(
            label,
            style = MaterialTheme.typography.labelLarge,
            color = if (selected) Color.White else MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.padding(horizontal = 14.dp, vertical = 6.dp),
        )
    }
}

private fun hexColor(hex: String): Color =
    runCatching { Color(android.graphics.Color.parseColor(hex)) }.getOrDefault(Brand.Line)

/** 大类占比：一根分段横条 + 两列图例。颜色沿用服务端给的大类色，和饼图一致。 */
@Composable
private fun CategoryBar(inner: List<PieCategory>) {
    val cats = inner.filter { it.players > 0 }
    Row(
        Modifier
            .fillMaxWidth()
            .height(10.dp)
            .clip(RoundedCornerShape(5.dp)),
        horizontalArrangement = Arrangement.spacedBy(2.dp),
    ) {
        cats.forEach { c ->
            Box(
                Modifier
                    .weight(c.players.toFloat())
                    .fillMaxHeight()
                    .background(hexColor(c.color)),
            )
        }
    }
    Spacer(Modifier.height(8.dp))
    cats.chunked(2).forEach { pair ->
        Row(Modifier.fillMaxWidth().padding(vertical = 2.dp)) {
            pair.forEach { c ->
                Row(Modifier.weight(1f), verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        Modifier
                            .size(8.dp)
                            .clip(RoundedCornerShape(2.dp))
                            .background(hexColor(c.color)),
                    )
                    Spacer(Modifier.width(6.dp))
                    Text(
                        "${c.name} ${c.players}",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
            if (pair.size == 1) Spacer(Modifier.weight(1f))
        }
    }
}

/** 排行的一行：代表卡 + 卡组名 + 人数条；只有第一名用主色，其余灰色。 */
@Composable
private fun RankBarRow(r: DeckRank, max: Int, highlight: Boolean, last: Boolean, onClick: () -> Unit) {
    Column(Modifier.fillMaxWidth().clickable(onClick = onClick)) {
        Row(
            Modifier.fillMaxWidth().padding(vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                Modifier
                    .size(width = 38.dp, height = 34.dp)
                    .clip(RoundedCornerShape(7.dp))
                    .background(Color(0xFFE6EAF1)),
            ) {
                if (r.image != null) ArtworkImage(code = r.image, modifier = Modifier.fillMaxSize())
            }
            Spacer(Modifier.width(10.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    r.name,
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(5.dp))
                Box(
                    Modifier
                        .fillMaxWidth()
                        .height(6.dp)
                        .clip(RoundedCornerShape(3.dp))
                        .background(Brand.Line2),
                ) {
                    Box(
                        Modifier
                            .fillMaxWidth((r.players.toFloat() / max).coerceIn(0.02f, 1f))
                            .fillMaxHeight()
                            .clip(RoundedCornerShape(3.dp))
                            .background(if (highlight) MaterialTheme.colorScheme.primary else Brand.Ink3),
                    )
                }
            }
            Spacer(Modifier.width(10.dp))
            Text(
                "${r.players}",
                style = MaterialTheme.typography.titleSmall,
                textAlign = TextAlign.End,
                modifier = Modifier.widthIn(min = 28.dp),
            )
        }
        if (!last) HorizontalDivider(color = Brand.Line2)
    }
}
