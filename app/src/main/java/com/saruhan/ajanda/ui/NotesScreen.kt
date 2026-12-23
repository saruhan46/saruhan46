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
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.saruhan.ajanda.core.Notebook
import com.saruhan.ajanda.core.Page
import com.saruhan.ajanda.core.Paper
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
        ScreenHeader("Notlar") {
            Button({ naming = true }) { Icon(Icons.Rounded.Add, null); Text("Yeni defter", Modifier.padding(start = 8.dp)) }
        }
        if (books.isEmpty()) EmptyState(
            "Henüz defter yok", "Yeni defter ile bir konu açın; sayfalarına yazabilir ve çizebilirsiniz.", Modifier.fillMaxSize(),
        ) else LazyVerticalGrid(
            GridCells.Adaptive(180.dp), contentPadding = PaddingValues(24.dp, 8.dp, 24.dp, 24.dp),
            horizontalArrangement = Arrangement.spacedBy(20.dp), verticalArrangement = Arrangement.spacedBy(20.dp),
        ) {
            items(books, { it.id }) { book -> Cover(book, pages.count { it.notebookId == book.id }) { nav.openPage(book.id, null) } }
        }
    }
    if (naming) NameDialog("Yeni defter", confirm = "Oluştur", onDismiss = { naming = false }) {
        val book = Notebook(title = it, color = books.size % BranchColors.size)
        val page = Page(notebookId = book.id)
        repo.save(book)
        repo.save(page)
        nav.openPage(book.id, page.id)
    }
}

@Composable
private fun Cover(book: Notebook, count: Int, onOpen: () -> Unit) {
    val color = branchColor(book.color)
    Row(
        Modifier.height(224.dp).clip(RoundedCornerShape(6.dp, 18.dp, 18.dp, 6.dp)).background(color).clickable(onClick = onOpen),
    ) {
        Box(Modifier.width(14.dp).fillMaxHeight().background(Color.Black.copy(alpha = .18f)))
        Column(Modifier.fillMaxSize().padding(16.dp), Arrangement.SpaceBetween) {
            Text(
                book.title, color = Color.White, style = MaterialTheme.typography.titleLarge,
                maxLines = 4, overflow = TextOverflow.Ellipsis,
            )
            Text("$count sayfa", color = Color.White.copy(alpha = .85f), style = MaterialTheme.typography.labelLarge)
        }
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
            IconButton(back) { Icon(Icons.AutoMirrored.Rounded.ArrowBack, "Defterlere dön") }
            Row(Modifier.weight(1f)) {
                ScreenHeader(book.title, Modifier.padding(start = 0.dp)) {
                    IconButton({ renaming = true }) { Icon(Icons.Rounded.Edit, "Defterin adını değiştir") }
                    IconButton({ deleting = "book" }) { Icon(Icons.Rounded.Delete, "Defteri sil") }
                }
            }
        }
        BoxWithConstraints(Modifier.weight(1f).padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) {
            val wide = maxWidth > 640.dp
            Row(Modifier.fillMaxSize(), Arrangement.spacedBy(16.dp)) {
                PageList(pages, nav, addPage, Modifier.width(if (wide) 220.dp else 96.dp).fillMaxHeight())
                if (current == null) {
                    if (pages.isEmpty()) EmptyState("Bu defter boş", "Sayfa ekle ile başlayın.", Modifier.weight(1f).fillMaxHeight())
                } else Column(Modifier.weight(1f).fillMaxHeight()) {
                    val state = rememberPageState(current, repo)
                    if (state != null && state.page.id == current.id) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            PageTitle(state, Modifier.weight(1f))
                            nodes.find { it.pageId == current.id }?.let { node ->
                                IconButton({ nav.openMap(node.mapId, node.id) }) { Icon(Icons.Rounded.Hub, "Haritada göster") }
                            }
                            IconButton({ deleting = "page" }) { Icon(Icons.Rounded.Delete, "Sayfayı sil") }
                        }
                        PageEditor(state, pen, settings, Modifier.weight(1f))
                    }
                }
            }
        }
    }

    if (renaming) NameDialog("Defterin adı", book.title, onDismiss = { renaming = false }) { repo.save(book.copy(title = it)) }
    when (deleting) {
        "book" -> ConfirmDialog(
            "Defter silinsin mi?", "\"${book.title}\" ve içindeki ${pages.size} sayfa kalıcı olarak silinir.", "Sil", { deleting = null },
        ) { back(); repo.deleteNotebook(book.id) }
        "page" -> ConfirmDialog(
            "Sayfa silinsin mi?", "Sayfadaki yazı ve çizimler kalıcı olarak silinir.", "Sil", { deleting = null },
        ) {
            val id = nav.pageId
            nav.pageId = pages.firstOrNull { it.id != id }?.id
            if (id != null) repo.deletePage(id)
        }
    }
}

private fun Page.label(index: Int) =
    title.ifBlank { text.lineSequence().firstOrNull { it.isNotBlank() }?.trim() ?: "Sayfa ${index + 1}" }

@Composable
private fun PageList(pages: List<Page>, nav: Nav, onAdd: () -> Unit, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    Column(modifier) {
        LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            items(pages.size, { pages[it].id }) { i ->
                val selected = pages[i].id == nav.pageId
                Text(
                    pages[i].label(i),
                    Modifier.fillMaxWidth().clip(MaterialTheme.shapes.small)
                        .background(if (selected) scheme.secondaryContainer else Color.Transparent)
                        .clickable { nav.pageId = pages[i].id }.padding(12.dp),
                    maxLines = 2, overflow = TextOverflow.Ellipsis,
                )
            }
        }
        TextButton(onAdd, Modifier.fillMaxWidth()) { Icon(Icons.Rounded.Add, null); Text("Sayfa ekle", Modifier.padding(start = 4.dp)) }
    }
}

@Composable
private fun PageTitle(state: PageState, modifier: Modifier) {
    val scheme = MaterialTheme.colorScheme
    var title by remember(state) { mutableStateOf(state.page.title) }
    BasicTextField(
        title,
        { title = it; state.update { page -> page.copy(title = it) } },
        modifier.padding(vertical = 8.dp).semantics { contentDescription = "Sayfa başlığı" },
        singleLine = true,
        textStyle = MaterialTheme.typography.titleLarge.copy(color = scheme.onSurface),
        cursorBrush = SolidColor(scheme.primary),
        keyboardOptions = KeyboardOptions(KeyboardCapitalization.Sentences),
        decorationBox = { field ->
            Box {
                if (title.isEmpty()) Text("Başlık", style = MaterialTheme.typography.titleLarge, color = scheme.outline)
                field()
            }
        },
    )
}
