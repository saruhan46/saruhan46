package com.saruhan.ajanda.ui

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit
import com.saruhan.ajanda.core.Lang
import com.saruhan.ajanda.core.t

enum class ThemeChoice(private val text: String) { SYSTEM("Sistem"), LIGHT("Açık"), DARK("Koyu"); val label get() = t(text) }

class Settings(private val context: Context) {
    private val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

    private var themeState by mutableStateOf(
        ThemeChoice.entries.find { it.name == prefs.getString("theme", null) } ?: ThemeChoice.SYSTEM,
    )
    var theme: ThemeChoice
        get() = themeState
        set(value) { themeState = value; prefs.edit { putString("theme", value.name) } }

    var language: Lang = Lang.entries.find { it.code == prefs.getString("language", null) } ?: firstLanguage()
        set(value) { field = value; prefs.edit { putString("language", value.code) }; Lang.use(context, value) }

    init { Lang.use(context, language) }

    /** The device's language if the app has it. Whoever had the app before there was a choice keeps Turkish. */
    private fun firstLanguage(): Lang {
        val app = context.packageManager.getPackageInfo(context.packageName, 0)
        val first = if (app.firstInstallTime != app.lastUpdateTime) Lang.TURKISH else Lang.of(context.resources.configuration.locales)
        prefs.edit { putString("language", first.code) }
        return first
    }

    private var fingerState by mutableStateOf(prefs.getBoolean("fingerDraws", false))
    var fingerDraws: Boolean
        get() = fingerState
        set(value) { fingerState = value; prefs.edit { putBoolean("fingerDraws", value) } }
}
