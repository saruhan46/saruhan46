package com.saruhan.ajanda.core

import android.app.Application
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.time.LocalDate

@RunWith(AndroidJUnit4::class)
class LangTest {
    private val context get() = ApplicationProvider.getApplicationContext<Application>()
    private val slot = Regex("\\{\\d\\}")

    @After fun back() = Lang.use(context, Lang.TURKISH)

    @Test fun `every text is there in every language, with its slots`() {
        val source = File("src/main").walk().filter { it.extension == "kt" || it.extension == "js" }.joinToString("\n") { it.readText() }
        val used = (Regex("(?<!\\w)t\\(\"((?:[^\"\\\\]|\\\\.)*)\"").findAll(source) + Regex("(?<!\\w)t\\('((?:[^'\\\\]|\\\\.)*)'").findAll(source))
            .map { it.groupValues[1].replace(Regex("\\\\(.)"), "$1") }.toSet()
        assertTrue(used.size > 150)
        val labels = Status.entries.map { it.label } + Priority.entries.map { it.label } + Paper.entries.map { it.label } +
            com.saruhan.ajanda.ui.MapIcons.map { it.label } + com.saruhan.ajanda.ui.Section.entries.map { it.label } +
            com.saruhan.ajanda.ui.ThemeChoice.entries.map { it.label } + listOf("d MMMM EEEE", "d MMMM EEEE yyyy", "d MMM", "LLLL yyyy")
        for (lang in Lang.entries - Lang.TURKISH) {
            Lang.use(context, lang)
            val texts = Lang.current.texts
            assertEquals(lang.code, emptySet<String>(), used + labels - texts.keys)
            texts.forEach { (turkish, said) ->
                assertTrue("${lang.code}: $turkish", said.isNotBlank())
                assertEquals("${lang.code}: $turkish", slot.findAll(turkish).map { it.value }.sorted().toList(), slot.findAll(said).map { it.value }.sorted().toList())
            }
            LocalDate.of(2026, 12, 27).run { assertTrue(long().contains("27") && longWithYear().contains("2026") && short().contains("27")) }
        }
    }

    @Test fun `a new user gets the language of the device`() {
        fun of(vararg codes: String) = Lang.of(android.os.LocaleList.forLanguageTags(codes.joinToString(",")))
        assertEquals(Lang.TURKISH, of("tr-TR"))
        assertEquals(Lang.INDONESIAN, of("id-ID"))
        assertEquals(Lang.FRENCH, of("de-DE", "fr-FR"))
        assertEquals(Lang.ENGLISH, of("de-DE"))
    }

    @Test fun `whoever had the app before keeps Turkish, and a choice stays`() {
        val prefs = context.getSharedPreferences("settings", 0)
        val info = org.robolectric.Shadows.shadowOf(context.packageManager).getInternalMutablePackageInfo(context.packageName)
        context.resources.configuration.setLocale(java.util.Locale.FRENCH)
        fun start(updated: Long): Lang {
            info.firstInstallTime = 1; info.lastUpdateTime = updated
            return com.saruhan.ajanda.ui.Settings(context).language
        }
        prefs.edit().clear().commit()
        assertEquals(Lang.FRENCH, start(1))
        assertEquals("not lost at the first update", Lang.FRENCH, start(2))
        prefs.edit().clear().commit()
        assertEquals(Lang.TURKISH, start(2))
    }

    @Test fun `texts and dates follow the language`() {
        val day = LocalDate.of(2026, 12, 27)
        assertEquals("27 Aralık Pazar", day.long())
        Lang.use(context, Lang.ENGLISH)
        assertEquals("Sunday, 27 December", day.long())
        assertEquals("Tasks left: 3", t("{0} görev kaldı", 3))
        // What someone wrote may itself look like a slot.
        assertEquals("“{1}” and everything in it is deleted for good. Pages: 2", t("\"{0}\" ve içindeki {1} sayfa kalıcı olarak silinir.", "{1}", 2))
        Lang.use(context, Lang.RUSSIAN)
        assertEquals("Воскресенье, 27 декабря", day.long())
        Lang.use(context, Lang.CHINESE)
        assertEquals("12月27日 星期日", day.long())
    }
}
