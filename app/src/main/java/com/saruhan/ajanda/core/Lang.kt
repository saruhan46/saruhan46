package com.saruhan.ajanda.core

import android.content.Context
import android.os.LocaleList
import kotlinx.serialization.json.Json
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.map

/** A language the app can be used in. [title] is its own name for itself. */
enum class Lang(val code: String, val title: String) {
    TURKISH("tr", "Türkçe"), ENGLISH("en", "English"), CHINESE("zh", "中文"), HINDI("hi", "हिन्दी"), SPANISH("es", "Español"),
    ARABIC("ar", "العربية"), FRENCH("fr", "Français"), BENGALI("bn", "বাংলা"), PORTUGUESE("pt", "Português"), RUSSIAN("ru", "Русский"),
    INDONESIAN("id", "Bahasa Indonesia");

    /** Whether it is written from right to left. */
    val rtl get() = this == ARABIC
    val locale: Locale = Locale.forLanguageTag(code)

    companion object {
        private val spoken = MutableStateFlow(Words(TURKISH, emptyMap()))
        /** What [t] speaks. */
        val current: Words get() = spoken.value
        val changes: Flow<Lang> = spoken.map { it.lang }

        /** The first of the user's languages that the app has, or else English. */
        fun of(locales: LocaleList): Lang =
            (0 until locales.size()).firstNotNullOfOrNull { i -> entries.find { it.locale.language == locales[i].language } } ?: ENGLISH

        /** The Turkish texts are the keys, so Turkish itself needs no file. */
        fun use(context: Context, lang: Lang) {
            val words = if (lang == TURKISH) emptyMap() else
                context.assets.open("lang/${lang.code}.json").use { Json.decodeFromString<Map<String, String>>(it.readBytes().decodeToString()) }
            spoken.value = Words(lang, words)
        }
    }
}

/** The [texts] of one language by their Turkish. */
class Words(val lang: Lang, val texts: Map<String, String>) {
    private val formats = HashMap<String, DateTimeFormatter>()

    /** A date [pattern] is a text like any other, as languages order the parts differently. */
    @Synchronized fun format(pattern: String): DateTimeFormatter =
        formats.getOrPut(pattern) { DateTimeFormatter.ofPattern(texts[pattern] ?: pattern, lang.locale) }
}

private val Slot = Regex("\\{(\\d)\\}")

/** The Turkish [text] in the chosen language, with {0}, {1}… replaced by [values]. */
fun t(text: String, vararg values: Any): String {
    val said = Lang.current.texts[text] ?: text
    return if (values.isEmpty()) said else Slot.replace(said) { values[it.groupValues[1].toInt()].toString() }
}
