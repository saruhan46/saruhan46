package com.saruhan.ajanda.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.t

private val Light = lightColorScheme(
    primary = Color(0xFF0E5A54), onPrimary = Color.White,
    primaryContainer = Color(0xFFCBE6E1), onPrimaryContainer = Color(0xFF06332F),
    secondary = Color(0xFF4A625E), onSecondary = Color.White,
    secondaryContainer = Color(0xFFD5E5E1), onSecondaryContainer = Color(0xFF12302C),
    tertiary = Color(0xFFC2412D), onTertiary = Color.White,
    background = Color(0xFFF1F4F3), onBackground = Color(0xFF15211F),
    surface = Color(0xFFF1F4F3), onSurface = Color(0xFF15211F),
    surfaceVariant = Color(0xFFE1E8E6), onSurfaceVariant = Color(0xFF4C5B58),
    surfaceContainerLowest = Color.White, surfaceContainerLow = Color(0xFFFAFCFB),
    surfaceContainer = Color(0xFFE9EEEC), surfaceContainerHigh = Color(0xFFFAFCFB),
    surfaceContainerHighest = Color(0xFFDFE6E4),
    outline = Color(0xFF7A8986), outlineVariant = Color(0xFFCDD7D4),
    error = Color(0xFFB3261E),
    inverseSurface = Color(0xFF17302C), inverseOnSurface = Color.White,
)

private val Dark = darkColorScheme(
    primary = Color(0xFF84D2C6), onPrimary = Color(0xFF053631),
    primaryContainer = Color(0xFF17504A), onPrimaryContainer = Color(0xFFCBE6E1),
    secondary = Color(0xFFB1CCC6), onSecondary = Color(0xFF1C3531),
    secondaryContainer = Color(0xFF2B4642), onSecondaryContainer = Color(0xFFD5E5E1),
    tertiary = Color(0xFFFF9A86), onTertiary = Color(0xFF561206),
    background = Color(0xFF101917), onBackground = Color(0xFFE0E8E6),
    surface = Color(0xFF101917), onSurface = Color(0xFFE0E8E6),
    surfaceVariant = Color(0xFF2B3835), onSurfaceVariant = Color(0xFFAABAB6),
    surfaceContainerLowest = Color(0xFF192522), surfaceContainerLow = Color(0xFF1C2926),
    surfaceContainer = Color(0xFF16211E), surfaceContainerHigh = Color(0xFF22302D),
    surfaceContainerHighest = Color(0xFF2B3A36),
    outline = Color(0xFF82928E), outlineVariant = Color(0xFF354440),
    inverseSurface = Color(0xFFE0E8E6), inverseOnSurface = Color(0xFF15211F),
)

/** Colour [index] for thin lines on the background: the light itself in the dark, the deeper colour by day. */
@Composable
fun accent(index: Int) = if (LocalDark.current) neon(index) else branchColor(index)

val LocalDark = staticCompositionLocalOf { false }

/** Colours of map branches and notebooks. All carry white text. */
val BranchColors = listOf(
    Color(0xFF0F766E), Color(0xFFC2412D), Color(0xFF2F62B5), Color(0xFFA8590B),
    Color(0xFF7A4CB0), Color(0xFF3F7A2E), Color(0xFFB23A74), Color(0xFF52606D),
)

/** Where the gradient of each branch colour ends. These carry white text too. */
private val BranchEnds = listOf(
    Color(0xFF0369A1), Color(0xFFB3185F), Color(0xFF6D28D9), Color(0xFFC2412D),
    Color(0xFFB02A88), Color(0xFF0F766E), Color(0xFF7A4CB0), Color(0xFF2F62B5),
)

/** The light each branch gives off. */
private val Neon = listOf(
    Color(0xFF1FDCC8), Color(0xFFFF6B57), Color(0xFF4F9BFF), Color(0xFFFFAE2B),
    Color(0xFFB277FF), Color(0xFF6FDD4C), Color(0xFFFF5CA6), Color(0xFF93AED0),
)
private val NeonEnds = listOf(2, 6, 4, 1, 6, 0, 4, 2)
val onBranch = Color.White

fun branchEnd(index: Int) = BranchEnds[index.mod(BranchEnds.size)]
fun neon(index: Int) = Neon[index.mod(Neon.size)]
fun neonEnd(index: Int) = Neon[NeonEnds[index.mod(Neon.size)]]
fun branchColor(index: Int) = BranchColors[index.mod(BranchColors.size)]

/** Pen colours by index, so ink stays readable when the theme changes. */
@Composable
fun inkColors(): List<Color> = if (LocalDark.current) InkDark else InkLight

val InkNames get() = listOf(t("Mürekkep"), t("Mavi"), t("Kırmızı"), t("Yeşil"), t("Turuncu"))
private val InkLight = listOf(0xFF1B2624, 0xFF1F55B5, 0xFFC4321E, 0xFF23783B, 0xFFE08A12).map { Color(it) }
private val InkDark = listOf(0xFFE8EFED, 0xFF8DB4FF, 0xFFFF8F7C, 0xFF7FD493, 0xFFFFC163).map { Color(it) }

@OptIn(ExperimentalTextApi::class)
private fun display(weight: Int) =
    Font(R.font.bricolage, FontWeight(weight), variationSettings = FontVariation.Settings(FontVariation.weight(weight)))

val Display = FontFamily(display(500), display(700))

private val Type = Typography().run {
    copy(
        headlineLarge = headlineLarge.copy(fontFamily = Display, fontWeight = FontWeight.Bold),
        headlineMedium = headlineMedium.copy(fontFamily = Display, fontWeight = FontWeight.Bold),
        headlineSmall = headlineSmall.copy(fontFamily = Display, fontWeight = FontWeight.Bold),
        titleLarge = titleLarge.copy(fontFamily = Display, fontWeight = FontWeight.Bold),
        titleMedium = titleMedium.copy(fontFamily = Display, fontWeight = FontWeight.Medium),
    )
}

@Composable
fun AjandaTheme(choice: ThemeChoice = ThemeChoice.SYSTEM, content: @Composable () -> Unit) {
    val dark = choice.isDark()
    CompositionLocalProvider(LocalDark provides dark) {
        MaterialTheme(
            colorScheme = if (dark) Dark else Light,
            typography = Type,
            shapes = Shapes(small = RoundedCornerShape(8.dp), medium = RoundedCornerShape(14.dp), large = RoundedCornerShape(20.dp)),
            content = content,
        )
    }
}

@Composable
fun ThemeChoice.isDark() = when (this) {
    ThemeChoice.SYSTEM -> isSystemInDarkTheme()
    ThemeChoice.LIGHT -> false
    ThemeChoice.DARK -> true
}
