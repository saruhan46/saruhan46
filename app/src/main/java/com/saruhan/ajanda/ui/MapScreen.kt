package com.saruhan.ajanda.ui

import android.util.Log
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.Folder
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material.icons.rounded.MoreVert
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.MapEditor
import com.saruhan.ajanda.core.MapFolder
import com.saruhan.ajanda.core.MapNode
import com.saruhan.ajanda.core.MindMap
import com.saruhan.ajanda.core.NodeSize
import com.saruhan.ajanda.core.inside
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.core.tree
import com.saruhan.ajanda.data.Repository
import java.io.IOException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

@Composable
fun MapScreen(repo: Repository, nav: Nav) {
    val maps by repo.maps.collectAsStateWithLifecycle(null)
    val folders by repo.folders.collectAsStateWithLifecycle(null)
    val all = maps ?: return
    val open = all.find { it.id == nav.mapId }
    if (open == null) MapGrid(all, folders ?: return, repo, nav) else key(open.id) { MapEditorScreen(open, repo, nav) }
}

/** What is being asked about a map or a folder. */
private sealed interface Asking {
    data object NewMap : Asking
    data object NewFolder : Asking
    data object Fetch : Asking
    data class DeleteMap(val map: MindMap) : Asking
    data class MoveMap(val map: MindMap) : Asking
    data class RenameFolder(val folder: MapFolder) : Asking
    data class MoveFolder(val folder: MapFolder) : Asking
    data class DeleteFolder(val folder: MapFolder) : Asking
}

@Composable
private fun MapGrid(maps: List<MindMap>, folders: List<MapFolder>, repo: Repository, nav: Nav) {
    val nodes by repo.nodes.collectAsStateWithLifecycle(emptyList())
    val byMap = remember(nodes) { nodes.groupBy { it.mapId } }
    val folder = folders.find { it.id == nav.folderId }
    val inner = folders.inside(folder?.id)
    val shown = maps.filter { it.folderId == folder?.id }
    var asking by remember { mutableStateOf<Asking?>(null) }
    var failed by remember { mutableStateOf(false) }
    val resolver = LocalContext.current.contentResolver
    val scope = rememberCoroutineScope()
    val pick = rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris ->
        scope.launch {
            // Added last to first, as the latest map is listed first.
            uris.asReversed().forEach { uri ->
                try {
                    (resolver.openInputStream(uri) ?: throw IOException("No stream")).use { repo.addMaps(it, nav.folderId) }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    Log.w("Ajanda", "Map file not added", e)
                    failed = true
                }
            }
        }
    }
    val addFile = { pick.launch(arrayOf("*/*")) }
    val up = { nav.folderId = folder?.parentId }
    BackHandler(folder != null, up)

    BoxWithConstraints(Modifier.fillMaxSize()) {
        val wide = maxWidth >= 600.dp
        Column(Modifier.fillMaxSize()) {
            Row(Modifier.padding(start = if (folder != null) 8.dp else 0.dp), verticalAlignment = Alignment.CenterVertically) {
                if (folder != null) IconButton(up) { Icon(Icons.AutoMirrored.Rounded.ArrowBack, t("Üst klasöre dön")) }
                Row(Modifier.weight(1f)) {
                    ScreenHeader(folder?.title ?: t("Haritalar")) {
                        if (wide && folder == null) OutlinedButton(addFile) { Text(t("Dosyadan ekle")) }
                        OutlinedButton({ asking = Asking.NewFolder }) { Text(t("Yeni klasör")) }
                        Button({ asking = Asking.NewMap }) {
                            if (wide) Icon(Icons.Rounded.Add, null, Modifier.padding(end = 8.dp))
                            Text(t("Yeni harita"))
                        }
                        if (!wide || folder != null) Menu(t("Diğer işlemler")) { item ->
                            item(t("Dosyadan ekle"), addFile)
                            if (folder != null) {
                                item(t("Mevcut haritaları getir")) { asking = Asking.Fetch }
                                folderItems(folder, item) { asking = it }
                            }
                        }
                    }
                }
            }
            if (inner.isEmpty() && shown.isEmpty()) {
                if (folder == null) EmptyState(
                    t("Henüz harita yok"), t("Ortaya bir konu yazın, dallara ayırın; dalları göreve ya da nota çevirin."), Modifier.fillMaxSize(),
                ) else Column(Modifier.fillMaxSize(), Arrangement.Center, Alignment.CenterHorizontally) {
                    EmptyState(t("Bu klasör boş"), t("Yeni harita ile başlayın ya da var olan haritalarınızı buraya alın."))
                    if (maps.isNotEmpty()) OutlinedButton({ asking = Asking.Fetch }) { Text(t("Mevcut haritaları getir")) }
                }
            } else LazyVerticalGrid(
                GridCells.Adaptive(260.dp), contentPadding = PaddingValues(24.dp, 8.dp, 24.dp, 24.dp),
                horizontalArrangement = Arrangement.spacedBy(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp),
            ) {
                items(inner, { it.id }) { item ->
                    FolderCard(item, maps.filter { it.folderId == item.id }, folders.inside(item.id).size, byMap, { asking = it }) { nav.folderId = item.id }
                }
                items(shown, { it.id }) { map ->
                    Column(Modifier.glass().clickable { nav.openMap(map.id) }) {
                        Thumbnail(byMap[map.id].orEmpty(), Modifier.fillMaxWidth().height(150.dp).padding(16.dp))
                        CardFoot(map.title, null, t("{0} haritası için işlemler", map.title)) { item ->
                            item(t("Klasöre taşı")) { asking = Asking.MoveMap(map) }
                            item(t("Sil")) { asking = Asking.DeleteMap(map) }
                        }
                    }
                }
            }
        }
    }

    val done = { asking = null }
    when (val now = asking) {
        null -> {}
        Asking.NewMap -> NameDialog(t("Yeni harita"), confirm = t("Oluştur"), onDismiss = done) { nav.openMap(repo.createMap(it, folder?.id).id) }
        Asking.NewFolder -> NameDialog(t("Yeni klasör"), confirm = t("Oluştur"), onDismiss = done) { repo.save(newFolder(it, folder?.id, folders)) }
        Asking.Fetch -> FetchDialog(maps.filter { it.folderId != folder?.id }, folders, done) { repo.moveMaps(it, folder?.id) }
        is Asking.MoveMap -> FolderPicker(
            t("\"{0}\" nereye taşınsın?", now.map.title), folders.tree(), now.map.folderId, done, { newFolder(it, folder?.id, folders).also(repo::save).id },
        ) { repo.moveMaps(listOf(now.map.id), it) }
        is Asking.MoveFolder -> FolderPicker(
            t("\"{0}\" nereye taşınsın?", now.folder.title), folders.tree(without = now.folder.id), now.folder.parentId, done,
            { newFolder(it, now.folder.parentId, folders).also(repo::save).id },
        ) { repo.moveFolder(now.folder.id, it) }
        is Asking.RenameFolder -> NameDialog(t("Klasörün adı"), now.folder.title, onDismiss = done) { repo.renameFolder(now.folder.id, it) }
        is Asking.DeleteFolder -> ConfirmDialog(
            t("Klasör silinsin mi?"), t("Yalnızca \"{0}\" klasörü silinir. İçindeki haritalar ve klasörler silinmez, bir üst düzeye taşınır.", now.folder.title), t("Sil"), done,
        ) {
            if (folder?.id == now.folder.id) up()
            repo.deleteFolder(now.folder.id)
        }
        is Asking.DeleteMap -> ConfirmDialog(
            t("Harita silinsin mi?"), t("\"{0}\" kalıcı olarak silinir. Dallardan oluşan görev ve notlar kalır.", now.map.title), t("Sil"), done,
        ) { repo.deleteMap(now.map.id) }
    }
    if (failed) AlertDialog(
        onDismissRequest = { failed = false },
        title = { Text(t("Dosya eklenemedi")) },
        text = { Text(t("Harita dosyası (.mm) ya da içinde harita dosyaları olan bir .zip seçin. Mevcut haritalarınız değişmedi.")) },
        confirmButton = { TextButton({ failed = false }) { Text(t("Tamam")) } },
    )
}

private fun newFolder(title: String, parent: String?, folders: List<MapFolder>) =
    MapFolder(title = title, parentId = parent, color = folders.size % BranchColors.size)

private typealias MenuItem = @Composable (label: String, onClick: () -> Unit) -> Unit

@Composable
private fun folderItems(folder: MapFolder, item: MenuItem, ask: (Asking) -> Unit) {
    item(t("Klasörün adını değiştir")) { ask(Asking.RenameFolder(folder)) }
    item(t("Klasörü taşı")) { ask(Asking.MoveFolder(folder)) }
    item(t("Klasörü sil")) { ask(Asking.DeleteFolder(folder)) }
}

@Composable
private fun Menu(label: String, items: @Composable (MenuItem) -> Unit) = Box {
    var open by remember { mutableStateOf(false) }
    IconButton({ open = true }) { Icon(Icons.Rounded.MoreVert, label) }
    DropdownMenu(open, { open = false }) {
        items { text, onClick -> DropdownMenuItem({ Text(text) }, { open = false; onClick() }) }
    }
}

@Composable
private fun CardFoot(title: String, detail: String?, menu: String, items: @Composable (MenuItem) -> Unit) =
    Row(Modifier.padding(start = 16.dp, end = 4.dp, bottom = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
            if (detail != null) Text(detail, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Menu(menu, items)
    }

/** A lit folder with a look at the first maps in it. */
@Composable
private fun FolderCard(
    folder: MapFolder, maps: List<MindMap>, inner: Int, byMap: Map<String, List<MapNode>>, ask: (Asking) -> Unit, onOpen: () -> Unit,
) {
    val light = neon(folder.color)
    val shape = RoundedCornerShape(20.dp)
    Column(
        Modifier.glow(light, 20.dp, 6.dp).glass().background(Brush.linearGradient(listOf(light.copy(alpha = .3f), light.copy(alpha = .05f))))
            .border(1.5.dp, light.copy(alpha = .8f), shape).clickable(onClick = onOpen),
    ) {
        Row(Modifier.fillMaxWidth().height(150.dp).padding(16.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
            Box(
                Modifier.size(64.dp).background(Brush.linearGradient(listOf(branchColor(folder.color), branchEnd(folder.color))), RoundedCornerShape(18.dp)),
                Alignment.Center,
            ) { Icon(Icons.Rounded.Folder, null, Modifier.size(36.dp), tint = onBranch) }
            Column(Modifier.weight(1f), Arrangement.spacedBy(8.dp)) {
                maps.take(2).forEach { map ->
                    Thumbnail(
                        byMap[map.id].orEmpty(),
                        Modifier.fillMaxWidth().height(54.dp).background(MaterialTheme.colorScheme.surface.copy(alpha = .55f), RoundedCornerShape(12.dp)).padding(8.dp),
                    )
                }
            }
        }
        val detail = listOfNotNull(t("{0} klasör", inner).takeIf { inner > 0 }, t("{0} harita", maps.size).takeIf { maps.isNotEmpty() || inner == 0 })
        CardFoot(folder.title, detail.joinToString(", "), t("{0} klasörü için işlemler", folder.title)) { folderItems(folder, it, ask) }
    }
}

/** Asks for one of [tree]'s folders, the top (null), or a new one made by [create], which returns its id. */
@Composable
private fun FolderPicker(
    title: String, tree: List<Pair<MapFolder, Int>>, current: String?, onDismiss: () -> Unit, create: (String) -> String, onPick: (String?) -> Unit,
) {
    var naming by remember { mutableStateOf(false) }
    if (naming) return NameDialog(t("Yeni klasör"), confirm = t("Oluştur ve taşı"), onDismiss = onDismiss) { onPick(create(it)) }
    val scheme = MaterialTheme.colorScheme
    @Composable
    fun Choice(icon: ImageVector, tint: Color, label: String, depth: Int, here: Boolean, onClick: () -> Unit) = Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).clickable(!here, onClick = onClick)
            .padding(start = 8.dp + 20.dp * depth.coerceAtMost(6), end = 8.dp, top = 12.dp, bottom = 12.dp),
        Arrangement.spacedBy(12.dp), Alignment.CenterVertically,
    ) {
        Icon(icon, null, tint = tint)
        Text(label, Modifier.weight(1f), color = if (here) scheme.onSurfaceVariant else scheme.onSurface, maxLines = 1, overflow = TextOverflow.Ellipsis)
        if (here) Text(t("Şu an burada"), style = MaterialTheme.typography.labelMedium, color = scheme.onSurfaceVariant)
    }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = {
            LazyColumn {
                item { Choice(Icons.Rounded.Hub, scheme.primary, t("Haritalar (klasörsüz)"), 0, current == null) { onPick(null); onDismiss() } }
                items(tree, { it.first.id }) { (folder, depth) ->
                    Choice(Icons.Rounded.Folder, accent(folder.color), folder.title, depth, current == folder.id) { onPick(folder.id); onDismiss() }
                }
                item { Choice(Icons.Rounded.Add, scheme.primary, t("Yeni klasöre"), 0, false) { naming = true } }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    )
}

/** Asks which of [maps] to bring in. */
@Composable
private fun FetchDialog(maps: List<MindMap>, folders: List<MapFolder>, onDismiss: () -> Unit, onPick: (List<String>) -> Unit) {
    var chosen by remember { mutableStateOf(emptySet<String>()) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(t("Hangi haritalar gelsin?")) },
        text = {
            if (maps.isEmpty()) Text(t("Bütün haritalar zaten bu klasörde."))
            LazyColumn {
                items(maps, { it.id }) { map ->
                    val on = map.id in chosen
                    Row(
                        Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp))
                            .toggleable(on, role = Role.Checkbox) { chosen = if (on) chosen - map.id else chosen + map.id }.padding(8.dp, 10.dp),
                        Arrangement.spacedBy(12.dp), Alignment.CenterVertically,
                    ) {
                        Checkbox(on, null)
                        Column(Modifier.weight(1f)) {
                            Text(map.title, maxLines = 2, overflow = TextOverflow.Ellipsis)
                            folders.find { it.id == map.folderId }?.let {
                                Text(it.title, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton({ onPick(maps.map { it.id }.filter(chosen::contains)); onDismiss() }, enabled = chosen.isNotEmpty()) { Text(t("Getir")) } },
        dismissButton = { TextButton(onDismiss) { Text(t("Vazgeç")) } },
    )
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
