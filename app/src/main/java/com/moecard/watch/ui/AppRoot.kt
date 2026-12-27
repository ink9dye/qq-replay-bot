package com.moecard.watch.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.foundation.background
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.filled.BarChart
import androidx.compose.material.icons.filled.Assessment
import androidx.compose.material3.NavigationDrawerItemDefaults
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import com.moecard.watch.ui.theme.Brand
import com.moecard.watch.ui.watch.BotStatusCard
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.PieChart
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.Public
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.NavigationDrawerItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import coil.compose.AsyncImage
import com.moecard.watch.BuildConfig
import com.moecard.watch.query.auth.AuthStore
import com.moecard.watch.query.model.QueryIdentity
import com.moecard.watch.query.net.QuerySession
import com.moecard.watch.ui.query.CardDetailScreen
import com.moecard.watch.ui.query.DeckDetailScreen
import com.moecard.watch.ui.query.LoginScreen
import com.moecard.watch.ui.query.PieScreen
import com.moecard.watch.ui.query.PlayerDetailScreen
import com.moecard.watch.ui.query.PlayerSubscribeAction
import com.moecard.watch.ui.query.RosterScreen
import com.moecard.watch.ui.query.SearchScreen
import com.moecard.watch.ui.query.SettingsScreen
import com.moecard.watch.ui.query.StatsHomeScreen
import com.moecard.watch.ui.query.SubsScreen
import com.moecard.watch.ui.watch.WatchScreen
import com.moecard.watch.tools.ToolKind
import com.moecard.watch.ui.tools.CannonScreen
import com.moecard.watch.ui.tools.SmallWorldScreen
import com.moecard.watch.ui.watch.WatchSetupScreen
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * 查询端主体导航：未登录 → 登录页；已登录 → 抽屉 + 手动返回栈。
 * 返回栈只压详情页（玩家 / 卡片），根目的地切换时清栈。
 */
sealed interface Dest {
    data object Roster : Dest
    data object Search : Dest
    data object Pie : Dest
    data object Subs : Dest
    data object Watch : Dest
    data object Settings : Dest
    data class Player(val name: String) : Dest
    data class Card(val code: Long, val name: String?) : Dest
    data class Deck(val name: String, val usage: Int) : Dest
    data object SmallWorld : Dest
    data object Cannon : Dest
    data object StatsHome : Dest
}

/**
 * 构筑页上的「小世界」「联立炮」按钮用它跳到计算器；不在 AppRoot 里（例如预览）时为 null，按钮不显示。
 */
val LocalToolLauncher = staticCompositionLocalOf<((ToolKind) -> Unit)?> { null }

private data class NavEntry(val dest: Dest, val label: String, val icon: ImageVector)

/** 侧边栏三组入口：查询 / 工具 / 系统。 */
private val navGroups = listOf(
    "查询" to listOf(
        NavEntry(Dest.Roster, "前百玩家", Icons.Filled.EmojiEvents),
        NavEntry(Dest.Pie, "前百统计", Icons.Filled.BarChart),
        NavEntry(Dest.Search, "搜索", Icons.Filled.Search),
        NavEntry(Dest.Subs, "订阅管理", Icons.Filled.Notifications),
    ),
    "工具" to listOf(
        NavEntry(Dest.SmallWorld, "小世界计算器", Icons.Filled.Public),
        NavEntry(Dest.Cannon, "联立炮计算器", Icons.Filled.Calculate),
    ),
    "系统" to listOf(
        NavEntry(Dest.Watch, "观战机器人", Icons.Filled.Visibility),
        NavEntry(Dest.Settings, "设置", Icons.Filled.Settings),
    ),
)

private fun titleOf(dest: Dest): String = when (dest) {
    Dest.Roster -> "MC 前百玩家"
    Dest.Search -> "搜索"
    Dest.Pie -> "前百统计"
    Dest.Subs -> "订阅管理"
    Dest.Watch -> "观战机器人"
    Dest.Settings -> "设置"
    is Dest.Player -> dest.name
    is Dest.Card -> dest.name ?: "卡片详情"
    is Dest.Deck -> dest.name
    Dest.SmallWorld -> "小世界计算器"
    Dest.Cannon -> "联立炮计算器"
    Dest.StatsHome -> "卡片、录像与胜率矩阵"
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AppRoot() {
    val session by QuerySession.session.collectAsStateWithLifecycle()

    if (session == null) {
        LoginScreen(onLoggedIn = { /* session flow 变化会自动切到主界面 */ })
        return
    }

    val backStack = remember { mutableStateListOf<Dest>(Dest.Roster) }
    val current = backStack.last()
    val drawerState = rememberDrawerState(initialValue = androidx.compose.material3.DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    val watchVm: MainViewModel = viewModel()

    // 首次登录的助战机器人引导：按身份持久化，只问一次。
    val ctx = LocalContext.current
    val authStore = remember { AuthStore(ctx) }
    val identity = session!!.identity

    // 统计入口是否显示：以 /query-api/me 的 features 为准，登录后台拉一次；拉不到就按未开放隐藏。
    var queryIdentity by remember(identity) { mutableStateOf<QueryIdentity?>(null) }
    LaunchedEffect(identity, drawerState.currentValue) {
        if (queryIdentity!=null && drawerState.currentValue==androidx.compose.material3.DrawerValue.Closed) return@LaunchedEffect
        queryIdentity = try {
            withContext(Dispatchers.IO) { QuerySession.api().me() }
        } catch (_: Exception) {
            null
        }
    }
    val statsEnabled = queryIdentity?.features?.any { it in setOf("stats.matrix","stats.card_report","stats.recordings","stats.cards_extra") } == true

    var onboarded by remember(identity) { mutableStateOf(authStore.isWatchOnboarded(identity)) }
    var setupMode by remember(identity) { mutableStateOf(false) }
    val watchConfig by watchVm.config.collectAsStateWithLifecycle()

    // 已经配好令牌和账号的老用户不再重复询问。
    LaunchedEffect(identity, watchConfig.token, watchConfig.accounts.size) {
        if (!onboarded && watchConfig.token.isNotBlank() && watchConfig.accounts.isNotEmpty()) {
            authStore.setWatchOnboarded(identity, true)
            onboarded = true
        }
    }

    // 构筑页的「小世界」「联立炮」按钮：压一层详情，返回键能回到构筑页
    val toolLauncher: (ToolKind) -> Unit = remember {
        { kind ->
            val dest = if (kind == ToolKind.SMALL_WORLD) Dest.SmallWorld else Dest.Cannon
            backStack.removeAll { it == dest }
            backStack.add(dest)
        }
    }

    // 详情页才拦截返回键：弹一层；根页面交给系统默认行为
    BackHandler(enabled = backStack.size > 1) { backStack.removeAt(backStack.lastIndex) }

    fun open(dest: Dest) {
        // 同名玩家/同卡重复打开时去重
        backStack.removeAll { it == dest }
        backStack.add(dest)
    }

    fun switchRoot(dest: Dest) {
        backStack.clear()
        backStack.add(dest)
        scope.launch { drawerState.close() }
    }

    // 引导页的返回：视为完成，回到首页。
    BackHandler(enabled = setupMode) {
        authStore.setWatchOnboarded(identity, true)
        onboarded = true
        setupMode = false
        switchRoot(Dest.Roster)
    }

    if (!onboarded && !setupMode) {
        AlertDialog(
            onDismissRequest = {
                // 点击外部等同“否”
                authStore.setWatchOnboarded(identity, true)
                onboarded = true
            },
            title = { Text("要开启助战机器人吗？") },
            text = {
                Text(
                    "助战机器人可以登录萌卡、进入房间帮好友与订阅对局录制回放。" +
                        "首次开启需要先准备观战接口令牌和萌卡账号，马上带你配置。",
                )
            },
            confirmButton = {
                TextButton(onClick = { setupMode = true }) { Text("是，去配置") }
            },
            dismissButton = {
                TextButton(
                    onClick = {
                        authStore.setWatchOnboarded(identity, true)
                        onboarded = true
                    },
                ) { Text("否，直接进首页") }
            },
        )
    }

    ModalNavigationDrawer(
        drawerState = drawerState,
        gesturesEnabled = !setupMode && (current != Dest.StatsHome || drawerState.isOpen),
        drawerContent = {
            ModalDrawerSheet(
                drawerShape = RoundedCornerShape(topEnd = 22.dp, bottomEnd = 22.dp),
                drawerContainerColor = MaterialTheme.colorScheme.surface,
            ) {
                Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState())) {
                    DrawerHeader(session!!.identity, session!!.role, session!!.writes)
                    BotStatusCard(
                        watchVm,
                        modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp),
                        onClick = { switchRoot(Dest.Watch) },
                    )
                    navGroups.forEach { (group, entries) ->
                        Text(
                            group,
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.outline,
                            modifier = Modifier.padding(start = 26.dp, top = 16.dp, bottom = 4.dp),
                        )
                        entries.forEach { e ->
                            val on = current == e.dest
                            NavigationDrawerItem(
                                label = {
                                    Text(
                                        e.label,
                                        fontWeight = if (on) FontWeight.SemiBold else FontWeight.Normal,
                                    )
                                },
                                icon = { Icon(e.icon, contentDescription = e.label) },
                                selected = on,
                                onClick = { switchRoot(e.dest) },
                                shape = RoundedCornerShape(12.dp),
                                colors = NavigationDrawerItemDefaults.colors(
                                    selectedContainerColor = Brand.BlueSoft,
                                    unselectedContainerColor = Color.Transparent,
                                    selectedIconColor = MaterialTheme.colorScheme.primary,
                                    selectedTextColor = MaterialTheme.colorScheme.primary,
                                    unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                    unselectedTextColor = MaterialTheme.colorScheme.onSurface,
                                ),
                                modifier = Modifier.padding(horizontal = 10.dp),
                            )
                        }
                    }
                    if (statsEnabled) {
                        Text(
                            "统计",
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.outline,
                            modifier = Modifier.padding(start = 26.dp, top = 16.dp, bottom = 4.dp),
                        )
                        val statsOn = current == Dest.StatsHome
                        NavigationDrawerItem(
                            label = {
                                Text(
                                    "卡片、录像与胜率矩阵",
                                    fontWeight = if (statsOn) FontWeight.SemiBold else FontWeight.Normal,
                                )
                            },
                            icon = { Icon(Icons.Filled.Assessment, contentDescription = "统计") },
                            selected = statsOn,
                            onClick = { switchRoot(Dest.StatsHome) },
                            shape = RoundedCornerShape(12.dp),
                            colors = NavigationDrawerItemDefaults.colors(
                                selectedContainerColor = Brand.BlueSoft,
                                unselectedContainerColor = Color.Transparent,
                                selectedIconColor = MaterialTheme.colorScheme.primary,
                                selectedTextColor = MaterialTheme.colorScheme.primary,
                                unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                unselectedTextColor = MaterialTheme.colorScheme.onSurface,
                            ),
                            modifier = Modifier.padding(horizontal = 10.dp),
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    Text(
                        "戏王版权局 · v${BuildConfig.VERSION_NAME}",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.outline,
                        modifier = Modifier.padding(horizontal = 26.dp, vertical = 12.dp),
                    )
                }
            }
        },
    ) {
        Scaffold(
            topBar = {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = MaterialTheme.colorScheme.background,
                        scrolledContainerColor = MaterialTheme.colorScheme.background,
                    ),
                    title = {
                        Text(
                            if (setupMode) "开启助战机器人" else titleOf(current),
                            maxLines = 1,
                        )
                    },
                    navigationIcon = {
                        when {
                            setupMode -> TextButton(
                                onClick = {
                                    authStore.setWatchOnboarded(identity, true)
                                    onboarded = true
                                    setupMode = false
                                    switchRoot(Dest.Roster)
                                },
                            ) { Text("跳过") }
                            backStack.size > 1 -> IconButton(
                                onClick = { backStack.removeAt(backStack.lastIndex) },
                            ) {
                                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "返回")
                            }
                            else -> IconButton(onClick = { scope.launch { drawerState.open() } }) {
                                Icon(Icons.Filled.Menu, contentDescription = "菜单")
                            }
                        }
                    },
                    actions = {
                        // 玩家详情：订阅开关放到标题栏右上角（铃铛），不再占一整张卡片
                        val dest = current
                        if (!setupMode && dest is Dest.Player) PlayerSubscribeAction(dest.name)
                    },
                )
            },
        ) { padding ->
            CompositionLocalProvider(LocalToolLauncher provides toolLauncher) {
            Column(Modifier.fillMaxWidth().padding(padding)) {
                if (setupMode) {
                    WatchSetupScreen(watchVm, onDone = {
                        authStore.setWatchOnboarded(identity, true)
                        onboarded = true
                        setupMode = false
                        switchRoot(Dest.Roster)
                    })
                } else when (val dest = current) {
                    Dest.Roster -> RosterScreen(onOpenPlayer = { open(Dest.Player(it)) })
                    Dest.Search -> SearchScreen(
                        onOpenPlayer = { open(Dest.Player(it)) },
                        onOpenCard = { code, name -> open(Dest.Card(code, name)) },
                        onOpenDeck = { name, usage -> open(Dest.Deck(name, usage)) },
                    )
                    Dest.Pie -> PieScreen(
                        onOpenDeck = { name, usage -> open(Dest.Deck(name, usage)) },
                    )
                    Dest.Subs -> SubsScreen(onOpenPlayer = { open(Dest.Player(it)) })
                    Dest.Watch -> WatchScreen(watchVm)
                    Dest.Settings -> SettingsScreen(onLoggedOut = { /* session 流清空自动回登录页 */ })
                    is Dest.Player -> PlayerDetailScreen(dest.name)
                    is Dest.Card -> CardDetailScreen(dest.code, dest.name)
                    is Dest.Deck -> DeckDetailScreen(
                        deckName = dest.name,
                        usageHint = dest.usage,
                        onOpenPlayer = { open(Dest.Player(it)) },
                    )
                    Dest.SmallWorld -> SmallWorldScreen()
                    Dest.Cannon -> CannonScreen()
                    Dest.StatsHome -> StatsHomeScreen()
                }
            }
            }
        }
    }
}

@Composable
private fun DrawerHeader(identity: String, role: String, writes: Boolean) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(start = 20.dp, end = 16.dp, top = 28.dp, bottom = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        // QQ 官方头像 CDN；加载失败自动回落为浅蓝圆底
        AsyncImage(
            model = "https://q1.qlogo.cn/g?b=qq&nk=$identity&s=100",
            contentDescription = "头像",
            modifier = Modifier
                .size(46.dp)
                .clip(CircleShape)
                .background(Brand.BlueSoft),
        )
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(
                "戏王版权局",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
            )
            Text(
                buildString {
                    append(identity.ifBlank { "已登录" })
                    append(" · 角色 ")
                    append(role)
                    if (writes) append(" · 可写")
                },
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.outline,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
private fun Tag(text: String) {
    Surface(
        color = MaterialTheme.colorScheme.secondaryContainer,
        shape = MaterialTheme.shapes.small,
        modifier = Modifier.padding(end = 4.dp),
    ) {
        Text(
            text,
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onSecondaryContainer,
            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
        )
    }
}
