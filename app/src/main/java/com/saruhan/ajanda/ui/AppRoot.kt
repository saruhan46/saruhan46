package com.saruhan.ajanda.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.MenuBook
import androidx.compose.material.icons.rounded.CalendarMonth
import androidx.compose.material.icons.rounded.Devices
import androidx.compose.material.icons.rounded.Hub
import androidx.compose.material.icons.rounded.Settings
import androidx.compose.material.icons.rounded.WbSunny
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.NavigationRail
import androidx.compose.material3.NavigationRailItem
import androidx.compose.material3.NavigationRailItemDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import com.saruhan.ajanda.core.Task
import com.saruhan.ajanda.core.t
import com.saruhan.ajanda.data.Repository
import com.saruhan.ajanda.web.WebLink
import java.time.LocalDate

enum class Section(private val text: String, val icon: ImageVector) {
    TODAY("Bugün", Icons.Rounded.WbSunny),
    MAP("Harita", Icons.Rounded.Hub),
    PLAN("Plan", Icons.Rounded.CalendarMonth),
    NOTES("Notlar", Icons.AutoMirrored.Rounded.MenuBook);

    val label get() = t(text)
}

/** Where the user is. Survives the process being killed. */
@Stable
class Nav {
    var section by mutableStateOf(Section.TODAY)
    var day by mutableStateOf(LocalDate.now())
    var mapId by mutableStateOf<String?>(null)
    /** A branch to centre on when the map opens. */
    var focusNodeId by mutableStateOf<String?>(null)
    /** The folder of maps being looked at; null for the top. */
    var folderId by mutableStateOf<String?>(null)
    var notebookId by mutableStateOf<String?>(null)
    var pageId by mutableStateOf<String?>(null)
    /** The task being edited or created. */
    var editing by mutableStateOf<Task?>(null)

    fun openDay(date: LocalDate) { day = date; section = Section.TODAY }
    fun openMap(id: String, nodeId: String? = null) { mapId = id; focusNodeId = nodeId; section = Section.MAP }
    fun openPage(notebook: String, page: String?) { notebookId = notebook; pageId = page; section = Section.NOTES }

    companion object {
        val Saver = listSaver<Nav, String?>(
            { listOf(it.section.name, it.day.toString(), it.mapId, it.notebookId, it.pageId, it.folderId) },
            { saved ->
                Nav().apply {
                    section = Section.valueOf(saved[0]!!)
                    day = LocalDate.parse(saved[1])
                    mapId = saved[2]; notebookId = saved[3]; pageId = saved[4]; folderId = saved.getOrNull(5)
                }
            },
        )
    }
}

@Composable
private fun SectionIcon(icon: ImageVector, selected: Boolean) = Box(
    if (selected) Modifier.glow(neon(0), 16.dp, 7.dp).size(56.dp, 32.dp).background(Lit, CircleShape) else Modifier.size(56.dp, 32.dp),
    Alignment.Center,
) { Icon(icon, null, tint = if (selected) onBranch else LocalContentColor.current) }

@Composable
fun AppRoot(repo: Repository, settings: Settings, editors: Editors, web: WebLink) {
    AjandaTheme(settings.theme) {
        val nav = rememberSaveable(saver = Nav.Saver) { Nav() }
        val pen = remember { PenState() }
        // Stays open when a new language restarts the screen.
        var showSettings by rememberSaveable { mutableStateOf(false) }
        var showWeb by remember { mutableStateOf(false) }
        // Bumped after a restore, so open editors reload instead of showing replaced data.
        var generation by remember { mutableIntStateOf(0) }
        val scheme = MaterialTheme.colorScheme

        BackHandler(nav.section != Section.TODAY) { nav.section = Section.TODAY }

        CompositionLocalProvider(LocalContentColor provides scheme.onBackground, LocalEditors provides editors) {
            BoxWithConstraints(Modifier.fillMaxSize().background(scheme.background).aurora(LocalDark.current).safeDrawingPadding()) {
                val content = @Composable { modifier: Modifier ->
                    Box(modifier) {
                        key(generation) {
                            when (nav.section) {
                                Section.TODAY -> TodayScreen(repo, settings, nav, pen)
                                Section.MAP -> MapScreen(repo, nav)
                                Section.PLAN -> PlanScreen(repo, nav)
                                Section.NOTES -> NotesScreen(repo, settings, nav, pen)
                            }
                        }
                    }
                }
                if (maxWidth >= 600.dp) Row(Modifier.fillMaxSize()) {
                    NavigationRail(containerColor = Color.Transparent) {
                        Spacer(Modifier.padding(top = 8.dp))
                        Section.entries.forEach { s ->
                            NavigationRailItem(
                                nav.section == s, { nav.section = s }, { SectionIcon(s.icon, nav.section == s) }, label = { Text(s.label) },
                                colors = NavigationRailItemDefaults.colors(indicatorColor = Color.Transparent),
                            )
                        }
                        Spacer(Modifier.weight(1f))
                        IconButton({ showWeb = true }) {
                            Icon(Icons.Rounded.Devices, t("Web bağlantısı"), tint = if (web.port != null) accent(0) else LocalContentColor.current)
                        }
                        IconButton({ showSettings = true }) { Icon(Icons.Rounded.Settings, t("Ayarlar")) }
                        Spacer(Modifier.padding(top = 8.dp))
                    }
                    content(Modifier.weight(1f))
                } else Column(Modifier.fillMaxSize()) {
                    content(Modifier.weight(1f))
                    NavigationBar(containerColor = Color.Transparent) {
                        Section.entries.forEach { s ->
                            NavigationBarItem(
                                nav.section == s, { nav.section = s }, { SectionIcon(s.icon, nav.section == s) }, label = { Text(s.label) },
                                colors = NavigationBarItemDefaults.colors(indicatorColor = Color.Transparent),
                            )
                        }
                        NavigationBarItem(
                            false, { showSettings = true }, { SectionIcon(Icons.Rounded.Settings, false) }, label = { Text(t("Ayarlar")) },
                        )
                    }
                }
            }
            nav.editing?.let { task -> key(task.id) { TaskDialog(task, repo, nav) } }
            if (showSettings) SettingsDialog(
                repo, settings,
                onRestored = {
                    nav.mapId = null; nav.folderId = null; nav.notebookId = null; nav.pageId = null
                    editors.clear()
                    generation++
                },
                onWeb = { showSettings = false; showWeb = true },
                onDismiss = { showSettings = false },
            )
            if (showWeb) WebDialog(web) { showWeb = false }
        }
    }
}
