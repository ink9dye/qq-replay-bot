package com.moecard.watch.ui.watch

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Tab
import androidx.compose.material3.TabRow
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.moecard.watch.ui.LogsTab
import com.moecard.watch.ui.MainViewModel
import com.moecard.watch.ui.TasksTab

/**
 * 观战机器人入口：顶部状态卡 + 在线设备 / 任务 / 日志三页签。
 * 设置与账号已移到「设置」页；这里只读展示服务器状态与本机任务。
 */
@Composable
fun WatchScreen(vm: MainViewModel) {
    var tab by rememberSaveable { mutableStateOf(0) }
    Column(modifier = Modifier.fillMaxSize()) {
        BotStatusCard(vm, modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp))
        Spacer(Modifier.height(8.dp))
        TabRow(
            selectedTabIndex = tab,
            containerColor = MaterialTheme.colorScheme.background,
        ) {
            Tab(selected = tab == 0, onClick = { tab = 0 }, text = { Text("在线设备") })
            Tab(selected = tab == 1, onClick = { tab = 1 }, text = { Text("任务") })
            Tab(selected = tab == 2, onClick = { tab = 2 }, text = { Text("日志") })
        }
        when (tab) {
            0 -> DeviceListTab(vm)
            1 -> TasksTab(vm)
            2 -> LogsTab(vm)
        }
    }
}
