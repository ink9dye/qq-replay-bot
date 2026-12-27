package com.moecard.watch.ui.watch

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.moecard.watch.ui.MainViewModel
import com.moecard.watch.ui.theme.Brand

/**
 * 观战机器人状态卡（深底）：侧边栏顶部常驻 + 观战机器人页顶部。
 * 数字来自本机 WatchManager 的本次运行统计，不发网络请求。
 */
@Composable
fun BotStatusCard(
    vm: MainViewModel,
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
) {
    val running by vm.isRunning.collectAsStateWithLifecycle()
    val stats by vm.stats.collectAsStateWithLifecycle()
    val config by vm.config.collectAsStateWithLifecycle()
    val clickable = if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier
    Column(
        modifier
            .clip(RoundedCornerShape(14.dp))
            .background(Brand.Panel)
            .then(clickable)
            .padding(horizontal = 14.dp, vertical = 12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier
                    .size(8.dp)
                    .clip(CircleShape)
                    .background(if (running) Brand.Online else Brand.PanelMuted),
            )
            Spacer(Modifier.width(8.dp))
            Text(
                if (running) "观战机器人运行中" else "观战机器人未运行",
                style = MaterialTheme.typography.titleSmall,
                color = Color.White,
                modifier = Modifier.weight(1f),
            )
            Text(
                "${config.accounts.size} 个萌卡账号",
                style = MaterialTheme.typography.labelSmall,
                color = Brand.PanelMuted,
            )
        }
        Spacer(Modifier.height(10.dp))
        Row(Modifier.fillMaxWidth()) {
            PanelStat("活跃", if (running) "${stats.active}/${stats.capacity}" else "0", Modifier.weight(1f))
            PanelStat("已保存", "${stats.saved}", Modifier.weight(1f))
            PanelStat("已上传", "${stats.uploaded}", Modifier.weight(1f))
            PanelStat("失败", "${stats.failed}", Modifier.weight(1f))
        }
    }
}

@Composable
private fun PanelStat(label: String, value: String, modifier: Modifier = Modifier) {
    Column(modifier) {
        Text(
            value,
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 1,
        )
        Text(label, style = MaterialTheme.typography.labelSmall, color = Brand.PanelMuted)
    }
}
