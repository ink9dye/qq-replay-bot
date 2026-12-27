package com.moecard.watch.ui.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

/**
 * 2.3 「清爽现代」配色：蓝 + 琥珀两色，其余全是中性灰。
 * 分层靠底色（浅灰底 + 白卡片），不靠阴影。
 */
object Brand {
    val Blue = Color(0xFF2457F5)
    val BlueSoft = Color(0xFFEEF2FF)
    val BlueLine = Color(0xFFDCE4FE)
    /** 只用来标前三名。 */
    val Amber = Color(0xFFF4A51C)
    val AmberSoft = Color(0xFFFEF5E4)
    val AmberInk = Color(0xFF8A5A00)
    val Ink = Color(0xFF14181F)
    val Ink2 = Color(0xFF4B5563)
    val Ink3 = Color(0xFF9AA1AC)
    val Bg = Color(0xFFF4F5F7)
    val Line = Color(0xFFE6E8EC)
    val Line2 = Color(0xFFF0F1F4)
    val Win = Color(0xFF16A34A)
    val Lose = Color(0xFFDC2626)
    /** 观战机器人状态卡的深底。 */
    val Panel = Color(0xFF14181F)
    val PanelMuted = Color(0xFFA8AFBB)
    val Online = Color(0xFF4ADE80)
}

private val LightColorScheme = lightColorScheme(
    primary = Brand.Blue,
    onPrimary = Color.White,
    primaryContainer = Brand.BlueSoft,
    onPrimaryContainer = Color(0xFF0B2A8A),
    inversePrimary = Color(0xFFB4C4FF),
    secondary = Brand.Ink2,
    onSecondary = Color.White,
    secondaryContainer = Brand.BlueSoft,
    onSecondaryContainer = Color(0xFF1E3A8A),
    tertiary = Brand.Amber,
    onTertiary = Color(0xFF3B2600),
    tertiaryContainer = Brand.AmberSoft,
    onTertiaryContainer = Brand.AmberInk,
    background = Brand.Bg,
    onBackground = Brand.Ink,
    surface = Color.White,
    onSurface = Brand.Ink,
    surfaceVariant = Color(0xFFEEF0F3),
    onSurfaceVariant = Brand.Ink2,
    surfaceTint = Color.White,
    inverseSurface = Brand.Ink,
    inverseOnSurface = Color.White,
    error = Brand.Lose,
    onError = Color.White,
    errorContainer = Color(0xFFFDECEC),
    onErrorContainer = Color(0xFF7F1D1D),
    outline = Brand.Ink3,
    outlineVariant = Brand.Line,
    scrim = Color(0xFF14181F),
    surfaceBright = Color.White,
    surfaceDim = Color(0xFFE9EBEF),
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color.White,
    surfaceContainer = Color(0xFFF7F8FA),
    surfaceContainerHigh = Color(0xFFF0F1F4),
    // 默认 Card 用这一层：设成白色，卡片在浅灰底上自然浮起
    surfaceContainerHighest = Color.White,
)

private val DarkColorScheme = darkColorScheme(
    primary = Color(0xFF8FA8FF),
    onPrimary = Color(0xFF0B1F66),
    primaryContainer = Color(0xFF1E3A8A),
    onPrimaryContainer = Color(0xFFDCE4FE),
    tertiary = Brand.Amber,
    onTertiary = Color(0xFF3B2600),
    background = Color(0xFF111318),
    surface = Color(0xFF1A1D23),
    surfaceContainerHighest = Color(0xFF1F232A),
)

private val BaseType = Typography()

/** 数字一律等宽（tnum），DP、胜率、张数上下对齐。 */
private fun TextStyle.tabular(weight: FontWeight? = null): TextStyle =
    copy(fontFeatureSettings = "tnum", fontWeight = weight ?: fontWeight)

private val AppTypography = Typography(
    displayLarge = BaseType.displayLarge.tabular(FontWeight.Bold),
    displayMedium = BaseType.displayMedium.tabular(FontWeight.Bold),
    displaySmall = BaseType.displaySmall.tabular(FontWeight.Bold),
    headlineLarge = BaseType.headlineLarge.tabular(FontWeight.Bold),
    headlineMedium = BaseType.headlineMedium.tabular(FontWeight.Bold),
    headlineSmall = BaseType.headlineSmall.tabular(FontWeight.Bold),
    titleLarge = BaseType.titleLarge.tabular(FontWeight.Bold),
    titleMedium = BaseType.titleMedium.tabular(FontWeight.SemiBold),
    titleSmall = BaseType.titleSmall.tabular(FontWeight.SemiBold),
    bodyLarge = BaseType.bodyLarge.tabular(),
    bodyMedium = BaseType.bodyMedium.tabular(),
    bodySmall = BaseType.bodySmall.tabular(),
    labelLarge = BaseType.labelLarge.tabular(),
    labelMedium = BaseType.labelMedium.tabular(),
    labelSmall = BaseType.labelSmall.tabular(),
)

private val AppShapes = Shapes(
    extraSmall = RoundedCornerShape(6.dp),
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(14.dp),
    large = RoundedCornerShape(16.dp),
    extraLarge = RoundedCornerShape(24.dp),
)

/**
 * 「浅色为主」：默认固定浅色，状态栏（themes.xml）也按浅色配。
 * 深色配色保留，想跟随系统时把调用处改成 MoeCardTheme(darkTheme = isSystemInDarkTheme())。
 */
@Composable
fun MoeCardTheme(
    darkTheme: Boolean = false,
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme,
        typography = AppTypography,
        shapes = AppShapes,
        content = content,
    )
}
