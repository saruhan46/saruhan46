package com.saruhan.ajanda.ui

import android.animation.ValueAnimator
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.withInfiniteAnimationFrameMillis
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.Notes
import androidx.compose.material.icons.rounded.CheckBox
import androidx.compose.material.icons.rounded.CheckBoxOutlineBlank
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.compositeOver
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.VectorGroup
import androidx.compose.ui.graphics.vector.VectorPath
import androidx.compose.ui.graphics.vector.toPath
import androidx.compose.ui.platform.LocalFontFamilyResolver
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.PlacedNode
import com.saruhan.ajanda.core.Status
import com.saruhan.ajanda.core.Task

/** Branches gliding from where they were ([from]) to where they are, while the view slides by [slide]. */
internal class Glide {
    var from by mutableStateOf<Map<String, Offset>>(emptyMap())
        private set
    var slide by mutableStateOf(Offset.Zero)
        private set
    val progress = Animatable(1f)

    fun set(from: Map<String, Offset>, slide: Offset) { this.from = from; this.slide = slide }

    suspend fun run() {
        progress.snapTo(0f)
        progress.animateTo(1f, tween(420, easing = FastOutSlowInEasing))
    }
}

/** Seconds since the map opened, or standing still if the user has turned animations off. */
@Composable
private fun rememberClock(): () -> Float {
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

/**
 * Three layers, so that the moving light does not redraw the text: links and glow, light, branches.
 */
@Composable
internal fun MapCanvas(
    placed: List<PlacedNode>, drag: Drag?, dragged: Set<String>, selected: String?, view: Viewport, glide: Glide, text: NodeText,
    tasks: Map<String, Task>, pages: Map<String, Page>, modifier: Modifier,
) {
    val scheme = MaterialTheme.colorScheme
    val dark = LocalDark.current
    val open = remember { outline(Icons.Rounded.CheckBoxOutlineBlank) }
    val done = remember { outline(Icons.Rounded.CheckBox) }
    val note = remember { outline(Icons.AutoMirrored.Rounded.Notes) }
    val icons = remember { HashMap<String, Path>() }
    fun icon(key: String?) = MapIcons.find { it.key == key }?.let { icons.getOrPut(it.key) { outline(it.image) } }
    val signs = remember(text) { HashMap<String, TextLayoutResult>() }
    val fonts = LocalFontFamilyResolver.current
    val measurer = remember { TextMeasurer(fonts, Density(1f), LayoutDirection.Ltr) }
    fun sign(label: String) =
        signs.getOrPut(label) { measurer.measure(label, TextStyle(fontSize = 12.sp, fontWeight = FontWeight.Bold)) }
    val clock = rememberClock()

    /** Where everything is drawn at this moment. */
    fun now(): List<PlacedNode> {
        val t = glide.progress.value
        return placed.map { p ->
            when {
                drag != null && p.node.id in dragged -> p.copy(x = p.x + drag.by.x, y = p.y + drag.by.y)
                t < 1f -> glide.from[p.node.id]?.let { p.copy(x = it.x + (p.x - it.x) * t, y = it.y + (p.y - it.y) * t) } ?: p
                else -> p
            }
        }
    }
    fun DrawScope.world(block: DrawScope.() -> Unit) {
        val pan = view.pan - glide.slide * (1 - glide.progress.value)
        withTransform({ translate(pan.x, pan.y); scale(view.zoom, view.zoom, Offset.Zero) }, block)
    }
    /** Branches on the way to the selected one, whose links light up. */
    val lit = remember(placed, selected) {
        val parents = placed.associate { it.node.id to it.node.parentId }
        generateSequence(selected) { parents[it] }.toSet()
    }

    Box(modifier) {
        Canvas(Modifier.fillMaxSize().graphicsLayer {}) {
            dots(view, scheme.outlineVariant)
            world {
                val shown = now()
                val byId = shown.associateBy { it.node.id }
                shown.find { it.node.parentId == null }?.let { aurora(it, dark) }
                shown.forEach { p ->
                    val parent = p.node.parentId?.let(byId::get) ?: return@forEach
                    val (from, to) = ends(parent, p)
                    val main = parent.node.parentId == null
                    val path = link(from, to)
                    val glow = neon(p.node.color)
                    val strength = if (p.node.id in lit) 1.6f else 1f
                    val width = if (main) 4.5f else 2.5f
                    drawPath(path, glow.copy(alpha = (if (dark) .13f else .16f) * strength), style = stroke(width * 4.4f))
                    drawPath(path, glow.copy(alpha = (if (dark) .24f else .26f) * strength), style = stroke(width * 2.2f))
                    val (start, end) = if (dark) glow to lerp(glow, neonEnd(p.node.color), .7f) else branchColor(p.node.color) to branchEnd(p.node.color)
                    drawPath(path, Brush.linearGradient(listOf(end, start), from, to), style = stroke(width))
                }
            }
        }
        Canvas(Modifier.fillMaxSize().graphicsLayer {}) {
            val time = clock()
            world {
                val shown = now()
                val byId = shown.associateBy { it.node.id }
                shown.forEach { p ->
                    val parent = p.node.parentId?.let(byId::get) ?: return@forEach
                    if (parent.node.parentId != null && p.node.id !in lit && parent.node.id != selected) return@forEach
                    val (from, to) = ends(parent, p)
                    light(from, to, p, time, dark)
                }
                shown.find { it.node.parentId == null }?.let { root ->
                    hub(root, time, dark, if (root.node.icon == "") null else icon(iconOf(root.node, true)) ?: icon("hub"), scheme.inverseSurface, scheme.inverseOnSurface)
                }
            }
        }
        Canvas(Modifier.fillMaxSize().graphicsLayer {}) {
            world {
                val shown = now()
                val root = shown.find { it.node.parentId == null }?.node?.id
                val opacity = glide.progress.value
                shown.forEach { p ->
                    val isRoot = p.node.id == root
                    val main = p.node.parentId == root
                    val color = branchColor(p.node.color)
                    val glow = neon(p.node.color)
                    val line = if (dark) glow else color
                    val topLeft = Offset(p.left, p.top)
                    val size = Size(p.size.width, p.size.height)
                    val radius = if (isRoot) size.height / 2 else if (main) minOf(size.height / 2, 24f) else 14f
                    fun outline(brush: Brush, by: Float, width: Float) = drawRoundRect(
                        brush, topLeft - Offset(by, by), Size(size.width + 2 * by, size.height + 2 * by), CornerRadius(radius + by), style = Stroke(width),
                    )
                    val across = { a: Color, b: Color -> Brush.linearGradient(listOf(a, b), topLeft, topLeft + Offset(size.width, size.height)) }

                    if (main) for (i in 1..3) outline(Brush.linearGradient(listOf(glow.copy(alpha = .17f), glow.copy(alpha = .17f))), i * 2.5f, 5f)
                    if (p.node.id == selected) outline(across(scheme.primary, line), 6f, 3f)
                    val ink = if (isRoot) scheme.inverseOnSurface else if (main) onBranch else scheme.onSurface
                    when {
                        isRoot -> drawRoundRect(rootBrush(p, scheme.inverseSurface, dark), topLeft, size, CornerRadius(radius))
                        main -> {
                            drawRoundRect(across(color, branchEnd(p.node.color)), topLeft, size, CornerRadius(radius))
                            outline(across(Color.White.copy(alpha = .55f), Color.White.copy(alpha = .05f)), -1f, 1.5f)
                        }
                        else -> {
                            val base = scheme.surfaceContainerLowest
                            drawRoundRect(
                                across(line.copy(alpha = if (dark) .26f else .17f).compositeOver(base), line.copy(alpha = .05f).compositeOver(base)),
                                topLeft, size, CornerRadius(radius),
                            )
                            outline(across(line.copy(alpha = .75f), line.copy(alpha = .2f)), 0f, 1.3f)
                        }
                    }

                    var textX = p.left + if (isRoot) PAD_X + 8 else PAD_X
                    if (text.hasPicture(p.node)) {
                        val at = Offset(p.left + PAD_X - 4 + PICTURE / 2 - 3, p.y)
                        val picture = icon(iconOf(p.node, main))
                        if (main) drawCircle(Color.White.copy(alpha = .2f), 14f, at)
                        if (picture != null) picture(picture, at, if (main) 18f else 20f, if (main) onBranch else line)
                        else sign("${p.node.position + 1}").let { drawText(it, onBranch, at - Offset(it.size.width / 2f, it.size.height / 2f)) }
                        textX += PICTURE
                    }
                    val layout = text.layout(p.node)
                    drawText(layout, ink, Offset(textX, p.y - layout.size.height / 2f), alpha = if (p.node.id in glide.from) 1f else opacity)
                    val (taskX, pageX) = badgeXs(p)
                    tasks[p.node.taskId]?.let { picture(if (it.status == Status.DONE) done else open, Offset(taskX!! + 10, p.y), 20f, ink) }
                    pages[p.node.pageId]?.let { picture(note, Offset(pageX!! + 10, p.y), 20f, ink) }
                    handleAt(p, isRoot)?.let { at ->
                        drawCircle(line.copy(alpha = .16f), HANDLE + 4f, at)
                        drawCircle(scheme.background, HANDLE + 1f, at)
                        drawCircle(line, HANDLE, at, style = Stroke(2f))
                        val label = sign(if (p.node.collapsed) "${p.childCount}" else "−")
                        drawText(label, line, at - Offset(label.size.width / 2f, label.size.height / 2f))
                    }
                }
            }
        }
    }
}

private fun ends(parent: PlacedNode, child: PlacedNode): Pair<Offset, Offset> {
    val side = if (child.x < parent.x) -1 else 1
    val from = if (parent.node.parentId == null) Offset(parent.x, parent.y) else Offset(parent.x + side * parent.size.width / 2, parent.y)
    return from to Offset(child.x - side * child.size.width / 2, child.y)
}

private fun rootBrush(root: PlacedNode, base: Color, dark: Boolean) = Brush.linearGradient(
    listOf(lerp(base, neon(0), if (dark) .35f else .12f), base, lerp(base, neon(4), if (dark) .35f else .3f)),
    Offset(root.left, root.top), Offset(root.right, root.bottom),
)

/** Soft coloured light behind the middle of the map. */
private fun DrawScope.aurora(root: PlacedNode, dark: Boolean) {
    val alpha = if (dark) .16f else .13f
    for ((color, dx, dy) in listOf(Triple(0, -420f, -160f), Triple(4, 420f, -120f), Triple(2, 0f, 260f))) {
        val at = Offset(root.x + dx, root.y + dy)
        drawCircle(Brush.radialGradient(listOf(neon(color).copy(alpha = alpha), Color.Transparent), at, 620f), 620f, at)
    }
}

/** Sparks running outwards along a link. */
private fun DrawScope.light(from: Offset, to: Offset, p: PlacedNode, time: Float, dark: Boolean) {
    val path = link(from, to)
    val gap = 210f
    // Each branch is a little out of step with the others.
    val phase = -(time * 90f + p.node.position * 67f) % gap
    fun spark(length: Float) = PathEffect.dashPathEffect(floatArrayOf(length, gap - length), phase + length)
    val glow = neon(p.node.color)
    drawPath(path, glow.copy(alpha = .5f), style = Stroke(9f, cap = StrokeCap.Round, pathEffect = spark(26f)))
    drawPath(path, if (dark) Color.White else lerp(glow, Color.White, .75f), style = Stroke(3f, cap = StrokeCap.Round, pathEffect = spark(18f)))
}

/** The rings round the central topic and the emblem above it. */
private fun DrawScope.hub(root: PlacedNode, time: Float, dark: Boolean, icon: Path?, base: Color, ink: Color) {
    val a = neon(0)
    val b = neon(4)
    val sweep = Brush.linearGradient(listOf(a, neon(2), b), Offset(root.left, root.top), Offset(root.right, root.bottom))
    fun ring(by: Float, width: Float, alpha: Float, effect: PathEffect? = null) = drawRoundRect(
        sweep, Offset(root.left - by, root.top - by), Size(root.size.width + 2 * by, root.size.height + 2 * by),
        CornerRadius(root.size.height / 2 + by), alpha = alpha, style = Stroke(width, cap = StrokeCap.Round, pathEffect = effect),
    )
    ring(5f, 10f, .22f)
    ring(5f, 2f, .9f)
    ring(13f, 2.5f, .95f, PathEffect.dashPathEffect(floatArrayOf(70f, 40f, 8f, 40f), -time * 26f))
    ring(20f, 1.2f, .55f, PathEffect.dashPathEffect(floatArrayOf(3f, 11f), time * 12f))

    if (icon == null) return
    val at = Offset(root.x, root.top - 66f)
    val r = 31f
    drawLine(sweep, Offset(at.x, at.y + r), Offset(at.x, root.top - 14), 2f, alpha = .8f)
    drawCircle(Brush.radialGradient(listOf(a.copy(alpha = if (dark) .4f else .32f), Color.Transparent), at, r * 2.1f), r * 2.1f, at)
    drawCircle(Brush.linearGradient(listOf(lerp(base, a, .3f), base, lerp(base, b, .45f)), at - Offset(r, r), at + Offset(r, r)), r, at)
    fun arc(radius: Float, start: Float, length: Float, color: Color, width: Float) = drawArc(
        color, start, length, false, at - Offset(radius, radius), Size(radius * 2, radius * 2), style = Stroke(width, cap = StrokeCap.Round),
    )
    drawCircle(sweep, r, at, style = Stroke(1.6f))
    for (i in 0..2) {
        arc(r + 6, time * 40 + i * 120, 70f, if (i == 1) b else a, 2.6f)
        arc(r + 12, -time * 24 + i * 120, 34f, neon(2).copy(alpha = .8f), 1.6f)
    }
    picture(icon, at, 34f, ink)
}

/** An icon as one shape. Unlike a painter, which keeps a bitmap, it stays sharp at any zoom. */
private fun outline(image: ImageVector) = Path().apply {
    fun add(group: VectorGroup) {
        for (part in group) when (part) {
            is VectorGroup -> add(part)
            is VectorPath -> addPath(part.pathData.toPath().apply { fillType = part.pathFillType })
        }
    }
    add(image.root)
}

/** Draws a 24 by 24 icon. */
private fun DrawScope.picture(icon: Path, at: Offset, size: Float, tint: Color) =
    withTransform({ translate(at.x - size / 2, at.y - size / 2); scale(size / 24, size / 24, Offset.Zero) }) { drawPath(icon, tint) }

private fun DrawScope.dots(view: Viewport, color: Color) {
    var step = 40 * view.zoom
    while (step < 28.dp.toPx()) step *= 2
    var x = view.pan.x.mod(step)
    while (x < size.width) {
        var y = view.pan.y.mod(step)
        while (y < size.height) {
            drawCircle(color, 1.2.dp.toPx(), Offset(x, y))
            y += step
        }
        x += step
    }
}
