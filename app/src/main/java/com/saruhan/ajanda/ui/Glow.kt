package com.saruhan.ajanda.ui

import android.animation.ValueAnimator
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.withInfiniteAnimationFrameMillis
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.compositeOver
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.core.Priority
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task

/** The app's light: teal through blue to violet, as on the maps. */
val Sweep = listOf(neon(0), neon(2), neon(4))

/** Dark enough to carry white text in either theme. */
val Lit = Brush.linearGradient(listOf(branchColor(0), branchColor(2)))

/** Seconds since this appeared, or standing still if the user has turned animations off. */
@Composable
internal fun rememberClock(): () -> Float {
    val seconds = remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) {
        if (!ValueAnimator.areAnimatorsEnabled()) return@LaunchedEffect
        var start = -1L
        var last = 0L
        while (true) withInfiniteAnimationFrameMillis { now ->
            if (start < 0) start = now
            // Smooth enough at 60 frames a second, on screens that could do 144.
            if (now - last >= 15) { last = now; seconds.floatValue = (now - start) / 1000f }
        }
    }
    return { seconds.floatValue }
}

/** Soft coloured light behind a whole screen. */
fun Modifier.aurora(dark: Boolean) = drawBehind {
    val alpha = if (dark) .17f else .15f
    for ((color, x, y) in listOf(Triple(0, .1f, .05f), Triple(4, .98f, .1f), Triple(2, .55f, 1.05f))) {
        val at = Offset(size.width * x, size.height * y)
        val radius = size.maxDimension * .55f
        drawCircle(Brush.radialGradient(listOf(neon(color).copy(alpha = alpha), Color.Transparent), at, radius), radius, at)
    }
}

/** A see-through panel with a lit edge. */
fun Modifier.glass(radius: Dp = 20.dp): Modifier = composed {
    val base = MaterialTheme.colorScheme.surfaceContainerLow
    val shape = RoundedCornerShape(radius)
    clip(shape).background(Brush.linearGradient(listOf(base.copy(alpha = .62f), base.copy(alpha = .82f))))
        .border(1.dp, Brush.linearGradient(listOf(neon(0).copy(alpha = .65f), neon(2).copy(alpha = .2f), neon(4).copy(alpha = .55f))), shape)
}

/** Light spilling out round a rounded box. */
fun Modifier.glow(color: Color, radius: Dp, reach: Dp = 9.dp) = drawBehind {
    val steps = 4
    for (i in 1..steps) {
        val by = reach.toPx() * i / steps
        drawRoundRect(
            color.copy(alpha = .13f), Offset(-by, -by), Size(size.width + 2 * by, size.height + 2 * by), CornerRadius(radius.toPx() + by),
        )
    }
}

/** A lit line with a spark running along it. */
@Composable
fun LightLine(modifier: Modifier = Modifier) {
    val clock = rememberClock()
    Canvas(modifier.fillMaxWidth().height(4.dp).graphicsLayer {}) {
        val y = size.height / 2
        drawLine(Brush.horizontalGradient(Sweep + Color.Transparent), Offset(0f, y), Offset(size.width, y), 2.dp.toPx(), StrokeCap.Round)
        val length = 90.dp.toPx()
        val x = (clock() / 7f % 1f) * (size.width + 2 * length) - length
        val spark = Brush.horizontalGradient(listOf(Color.Transparent, Color.White, Color.Transparent), x, x + length)
        val from = x.coerceIn(0f, size.width)
        val to = (x + length).coerceIn(0f, size.width)
        if (to > from) drawLine(spark, Offset(from, y), Offset(to, y), 2.5.dp.toPx())
    }
}

/** Rings turning round [content]; the inner one is lit as far as [part]. */
@Composable
fun Hud(part: Float, size: Dp, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    val clock = rememberClock()
    val lit by animateFloatAsState(part, label = "part")
    val track = MaterialTheme.colorScheme.outlineVariant
    Box(modifier.size(size), Alignment.Center) {
        Canvas(Modifier.fillMaxSize().graphicsLayer {}) {
            val unit = this.size.width / 120
            val sweep = Brush.linearGradient(Sweep)
            ring(46 * unit, 0f, 360f, Brush.linearGradient(listOf(track, track)), 5 * unit)
            if (lit > 0) {
                ring(46 * unit, -90f, 360 * lit, sweep, 13 * unit, .28f)
                ring(46 * unit, -90f, 360 * lit, sweep, 5 * unit)
            }
            val time = clock()
            rotate(time * 33) { for (i in 0..2) ring(54 * unit, i * 120f, 66f, sweep, 1.6f * unit) }
            rotate(-time * 15) { for (i in 0 until 30) ring(58 * unit, i * 12f, 3f, sweep, 1.4f * unit, .8f) }
        }
        content()
    }
}

private fun DrawScope.ring(radius: Float, start: Float, length: Float, brush: Brush, width: Float, alpha: Float = 1f) = drawArc(
    brush, start, length, false, center - Offset(radius, radius), Size(radius * 2, radius * 2), alpha, Stroke(width, cap = StrokeCap.Round),
)

/** The colour a task is known by, as an index of [neon]: urgent ones first, then by status. */
fun glowOf(task: Task) = if (task.priority == Priority.HIGH && task.status != Status.DONE) 1 else glowOf(task.status)

fun glowOf(status: Status) = when (status) { Status.TODO -> 3; Status.DOING -> 2; Status.DONE -> 5 }

/** A task's own light: a bright edge fading into the card. */
fun Modifier.taskLight(task: Task, radius: Dp, framed: Boolean): Modifier = composed {
    val light = neon(glowOf(task))
    val shape = RoundedCornerShape(radius)
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val fade = listOf(light.copy(alpha = .17f).compositeOver(Color.Transparent), light.copy(alpha = if (framed) .04f else 0f))
    clip(shape).background(Brush.horizontalGradient(if (rtl) fade.reversed() else fade))
        .then(if (framed) Modifier.border(1.dp, light.copy(alpha = .45f), shape) else Modifier)
        .drawBehind {
            val x = 5.dp.toPx().let { if (rtl) size.width - it else it }
            val inset = 11.dp.toPx().coerceAtMost(size.height / 3)
            for ((width, alpha) in listOf(8.dp to .16f, 3.dp to 1f)) {
                drawLine(light.copy(alpha = alpha), Offset(x, inset), Offset(x, size.height - inset), width.toPx(), StrokeCap.Round)
            }
        }
}
