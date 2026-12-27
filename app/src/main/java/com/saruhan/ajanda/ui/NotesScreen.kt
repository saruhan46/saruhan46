package com.saruhan.ajanda.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.MenuBook
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.Edit
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Paper
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.data.Repository

@Composable
fun NotesScreen(repo: Repository, settings: Settings, nav: Nav, pen: PenState) {
    val notebooks by repo.notebooks.collectAsStateWithLifecycle(null)
    val pages by repo.pages.collectAsStateWithLifecycle(emptyList())
    val books = notebooks ?: return
    val open = books.find { it.id == nav.notebookId }
    if (open == null) NotebookGrid(books, pages, repo, nav)
    else NotebookView(open, pages.filter { it.notebookId == open.id }, repo, settings, nav, pen)
}

@Composable
private fun NotebookGrid(books: List<Notebook>, pages: List<Page>, repo: Repository, nav: Nav) {
    var naming by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize()) {
        ScreenHeader(t("Notlar")) {
            Button({ naming = true }) { Icon(Icons.Rounded.Add, null); Text(t("Yeni defter"), Modifier.padding(start = 8.dp)) }
        }
        if (books.isEmpty()) EmptyState(
            t("Henüz defter yok"), t("Yeni defter ile bir konu açın; sayfalarına yazabilir ve çizebilirsiniz."), Modifier.fillMaxSize(),
        ) else LazyVerticalGrid(
            GridCells.Adaptive(150.dp), contentPadding = PaddingValues(24.dp, 8.dp, 24.dp, 24.dp),
            horizontalArrangement = Arrangement.spacedBy(20.dp), verticalArrangement = Arrangement.spacedBy(20.dp),
        ) {
            items(books, { it.id }) { book -> Cover(book, pages.count { it.notebookId == book.id }) { nav.openPage(book.id, null) } }
        }
    }
    if (naming) NameDialog(t("Yeni defter"), confirm = t("Oluştur"), onDismiss = { naming = false }) {
        val book = Notebook(title = it, color = books.size % BranchColors.size)
        val page = Page(notebookId = book.id)
        repo.save(book)
        repo.save(page)
        nav.openPage(book.id, page.id)
    }
}

@Composable
private fun Cover(book: Notebook, count: Int, onOpen: () -> Unit) {
    val light = neon(book.color)
    val shape = RoundedCornerShape(topStart = 8.dp, bottomStart = 8.dp, topEnd = 20.dp, bottomEnd = 20.dp)
    val icon = MapIcons.find { it.key == suggestedIcon(book.title) }?.image ?: Icons.AutoMirrored.Rounded.MenuBook
    Column(
        Modifier.glow(light, 20.dp).fillMaxWidth().aspectRatio(.75f).clip(shape)
            .background(Brush.linearGradient(listOf(branchColor(book.color), branchEnd(book.color)))).clickable(onClick = onOpen)
            .drawBehind {
                // Waves of light from the corner, and the spine.
                val corner = Offset(size.width, 0f)
                for (i in 1..14) drawCircle(Color.White.copy(alpha = .11f), i * 22.dp.toPx(), corner, style = Stroke(1.dp.toPx()))
                drawRect(Color.Black.copy(alpha = .3f), size = Size(14.dp.toPx(), size.height))
                drawRect(light, Offset(14.dp.toPx(), 0f), Size(2.dp.toPx(), size.height))
            }.padding(start = 32.dp, end = 16.dp, top = 20.dp, bottom = 16.dp),
    ) {
        Box(
            Modifier.size(56.dp).background(Color.White.copy(alpha = .16f), CircleShape).drawBehind {
                drawCircle(
                    Color.White.copy(alpha = .75f), size.width / 2,
                    style = Stroke(1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 5.dp.toPx()))),
                )
            },
            Alignment.Center,
        ) { Icon(icon, null, tint = onBranch) }
        Spacer(Modifier.weight(1f))
        Text(book.title, style = MaterialTheme.typography.titleLarge, color = onBranch, maxLines = 4, overflow = TextOverflow.Ellipsis)
        Text(t("{0} sayfa", count), Modifier.padding(top = 4.dp), style = MaterialTheme.typography.bodyMedium, color = onBranch)
    }
}

@Composable
private fun NotebookView(
    book: Notebook, pages: List<Page>, repo: Repository, settings: Settings, nav: Nav, pen: PenState,
) {
    var renaming by remember { mutableStateOf(false) }
    var deleting by remember { mutableStateOf<String?>(null) }
    val nodes by repo.nodes.collectAsStateWithLifecycle(emptyList())
    val current = pages.find { it.id == nav.pageId }
    val back = { nav.notebookId = null; nav.pageId = null }
    val addPage = {
        val page = Page(notebookId = book.id, paper = pages.lastOrNull()?.paper ?: Paper.LINED)
        repo.save(page)
        nav.pageId = page.id
    }
    BackHandler(onBack = back)
    LaunchedEffect(pages.isEmpty(), nav.pageId) { if (nav.pageId == null) nav.pageId = pages.firstOrNull()?.id }

    Column(Modifier.fillMaxSize()) {
        Row(Modifier.padding(start = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(back) { Icon(Icons.AutoMirrored.Rounded.ArrowBack, t("Defterlere dön")) }
            Row(Modifier.weight(1f)) {
                ScreenHeader(book.title, Modifier.padding(start = 0.dp)) {
                    IconButton({ renaming = true }) { Icon(Icons.Rounded.Edit, t("Defterin adını değiştir")) }
                    IconButton({ deleting = "book" }) { Icon(Icons.Rounded.Delete, t("Defteri sil")) }
                }
            }
        }
        BoxWithConstraints(Modifier.weight(1f).padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) {
            val wide = maxWidth > 640.dp
            Row(Modifier.fillMaxSize(), Arrangement.spacedBy(16.dp)) {
                PageList(pages, nav, book.color, addPage, Modifier.width(if (wide) 220.dp else 112.dp).fillMaxHeight())
                if (current == null) {
                    if (pages.isEmpty()) EmptyState(t("Bu defter boş"), t("Sayfa ekle ile başlayın."), Modifier.weight(1f).fillMaxHeight())
                } else Column(Modifier.weight(1f).fillMaxHeight()) {
                    val state = rememberPageState(current.id)
                    if (state != null && state.page.id == current.id) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            PageTitle(state, Modifier.weight(1f))
                            nodes.find { it.pageId == current.id }?.let { node ->
                                IconButton({ nav.openMap(node.mapId, node.id) }) { Icon(Icons.Rounded.Hub, t("Haritada göster")) }
                            }
                            IconButton({ deleting = "page" }) { Icon(Icons.Rounded.Delete, t("Sayfayı sil")) }
                        }
                        PageEditor(state, pen, settings, Modifier.weight(1f))
                    }
                }
            }
        }
    }

    if (renaming) NameDialog(t("Defterin adı"), book.title, onDismiss = { renaming = false }) { repo.save(book.copy(title = it)) }
    when (deleting) {
        "book" -> ConfirmDialog(
            t("Defter silinsin mi?"), t("\"{0}\" ve içindeki {1} sayfa kalıcı olarak silinir.", book.title, pages.size), t("Sil"), { deleting = null },
        ) { back(); repo.deleteNotebook(book.id) }
        "page" -> ConfirmDialog(
            t("Sayfa silinsin mi?"), t("Sayfadaki yazı ve çizimler kalıcı olarak silinir."), t("Sil"), { deleting = null },
        ) {
            val id = nav.pageId
            nav.pageId = pages.firstOrNull { it.id != id }?.id
            if (id != null) repo.deletePage(id)
        }
    }
}

internal fun Page.label(index: Int) =
    title.ifBlank { text.lineSequence().firstOrNull { it.isNotBlank() }?.trim() ?: t("Sayfa {0}", index + 1) }

@Composable
private fun PageList(pages: List<Page>, nav: Nav, color: Int, onAdd: () -> Unit, modifier: Modifier) {
    val light = neon(color)
    Column(modifier.glass()) {
        LazyColumn(Modifier.weight(1f).padding(6.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            items(pages.size, { pages[it].id }) { i ->
                val selected = pages[i].id == nav.pageId
                Text(
                    pages[i].label(i),
                    Modifier.fillMaxWidth().clip(MaterialTheme.shapes.small)
                        .then(
                            if (selected) Modifier.background(Brush.horizontalGradient(listOf(light.copy(alpha = .3f), Color.Transparent)))
                                .drawBehind { drawRect(light, size = Size(3.dp.toPx(), size.height)) } else Modifier,
                        )
                        .clickable { nav.pageId = pages[i].id }.padding(horizontal = 10.dp, vertical = 12.dp),
                    maxLines = 2, overflow = TextOverflow.Ellipsis,
                )
            }
        }
        TextButton(onAdd, Modifier.fillMaxWidth()) { Icon(Icons.Rounded.Add, null); Text(t("Sayfa ekle"), Modifier.padding(start = 4.dp)) }
    }
}

@Composable
private fun PageTitle(state: PageState, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    val title = state.page.title
    BasicTextField(
        title,
        { state.update { page -> page.copy(title = it) } },
        modifier.padding(vertical = 8.dp).semantics { contentDescription = t("Sayfa başlığı") },
        singleLine = true,
        textStyle = MaterialTheme.typography.titleLarge.copy(color = scheme.onSurface),
        cursorBrush = SolidColor(scheme.primary),
        keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences),
        decorationBox = { field ->
            Box {
                if (title.isEmpty()) Text(t("Başlık"), style = MaterialTheme.typography.titleLarge, color = scheme.outline)
                field()
            }
        },
    )
}
