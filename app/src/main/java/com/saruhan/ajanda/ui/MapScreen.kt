package com.saruhan.ajanda.ui

import android.util.Log
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.MapEditor
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.NodeSize
import com.saruhan.ajanda.data.Repository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import java.io.IOException

@Composable
fun MapScreen(repo: Repository, nav: Nav) {
    val maps by repo.maps.collectAsStateWithLifecycle(null)
    val all = maps ?: return
    val open = all.find { it.id == nav.mapId }
    if (open == null) MapGrid(all, repo, nav) else key(open.id) { MapEditorScreen(open, repo, nav) }
}

@Composable
private fun MapGrid(maps: List<MindMap>, repo: Repository, nav: Nav) {
    val nodes by repo.nodes.collectAsStateWithLifecycle(emptyList())
    val byMap = remember(nodes) { nodes.groupBy { it.mapId } }
    var naming by remember { mutableStateOf(false) }
    var deleting by remember { mutableStateOf<MindMap?>(null) }
    var failed by remember { mutableStateOf(false) }
    val scheme = MaterialTheme.colorScheme
    val resolver = LocalContext.current.contentResolver
    val scope = rememberCoroutineScope()
    val pick = rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris ->
        scope.launch {
            // Added last to first, as the latest map is listed first.
            uris.asReversed().forEach { uri ->
                try {
                    (resolver.openInputStream(uri) ?: throw IOException("No stream")).use { repo.addMaps(it) }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    Log.w("Ajanda", "Map file not added", e)
                    failed = true
                }
            }
        }
    }
    Column(Modifier.fillMaxSize()) {
        ScreenHeader("Haritalar") {
            OutlinedButton({ pick.launch(arrayOf("*/*")) }, Modifier.padding(end = 8.dp)) { Text("Dosyadan ekle") }
            Button({ naming = true }) { Icon(Icons.Rounded.Add, null); Text("Yeni harita", Modifier.padding(start = 8.dp)) }
        }
        if (maps.isEmpty()) EmptyState(
            "Henüz harita yok", "Ortaya bir konu yazın, dallara ayırın; dalları göreve ya da nota çevirin.", Modifier.fillMaxSize(),
        ) else LazyVerticalGrid(
            GridCells.Adaptive(260.dp), contentPadding = PaddingValues(24.dp, 8.dp, 24.dp, 24.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            items(maps, { it.id }) { map ->
                Column(
                    Modifier.clip(MaterialTheme.shapes.large).background(scheme.surfaceContainerLow)
                        .border(1.dp, scheme.outlineVariant, MaterialTheme.shapes.large)
                        .clickable { nav.openMap(map.id) },
                ) {
                    Thumbnail(byMap[map.id].orEmpty(), Modifier.fillMaxWidth().height(150.dp).padding(16.dp))
                    Row(Modifier.padding(start = 16.dp, end = 4.dp, bottom = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            map.title, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium,
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                        IconButton({ deleting = map }) {
                            Icon(Icons.Rounded.Delete, "${map.title} haritasını sil", tint = scheme.onSurfaceVariant)
                        }
                    }
                }
            }
        }
    }
    if (naming) NameDialog("Yeni harita", confirm = "Oluştur", onDismiss = { naming = false }) { nav.openMap(repo.createMap(it).id) }
    if (failed) AlertDialog(
        onDismissRequest = { failed = false },
        title = { Text("Dosya eklenemedi") },
        text = { Text("Harita dosyası (.mm) ya da içinde harita dosyaları olan bir .zip seçin. Mevcut haritalarınız değişmedi.") },
        confirmButton = { TextButton({ failed = false }) { Text("Tamam") } },
    )
    deleting?.let { map ->
        ConfirmDialog(
            "Harita silinsin mi?", "\"${map.title}\" kalıcı olarak silinir. Dallardan oluşan görev ve notlar kalır.", "Sil",
            { deleting = null },
        ) { repo.deleteMap(map.id) }
    }
}

@Composable
private fun Thumbnail(nodes: List<MapNode>, modifier: Modifier) {
    val root = MaterialTheme.colorScheme.primary
    if (nodes.none { it.parentId == null }) return Box(modifier)
    val placed = remember(nodes) { MapEditor(nodes) { NodeSize(100f, 34f) }.placed() }
    Canvas(modifier) {
        val left = placed.minOf { it.left }
        val top = placed.minOf { it.top }
        val width = placed.maxOf { it.right } - left
        val height = placed.maxOf { it.bottom } - top
        val zoom = minOf(size.width / width, size.height / height, 1.dp.toPx() * .8f)
        val origin = Offset((size.width - width * zoom) / 2, (size.height - height * zoom) / 2)
        val at = placed.associate { it.node.id to origin + Offset((it.x - left) * zoom, (it.y - top) * zoom) }
        placed.forEach { p ->
            val from = p.node.parentId?.let(at::get) ?: return@forEach
            drawPath(link(from, at.getValue(p.node.id)), Brush.linearGradient(listOf(branchEnd(p.node.color), neon(p.node.color)), from, at.getValue(p.node.id)), style = stroke(maxOf(3f * zoom, 1.5f)))
        }
        placed.forEach { p ->
            val box = Size(p.size.width * zoom, p.size.height * zoom)
            val corner = at.getValue(p.node.id) - Offset(box.width / 2, box.height / 2)
            val colors = if (p.node.parentId == null) listOf(root, lerp(root, neon(4), .5f)) else listOf(branchColor(p.node.color), branchEnd(p.node.color))
            drawRoundRect(Brush.linearGradient(colors, corner, corner + Offset(box.width, box.height)), corner, box, CornerRadius(box.height / 2))
        }
    }
}
