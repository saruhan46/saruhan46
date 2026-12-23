package com.saruhan.ajanda.ui

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit

enum class ThemeChoice(val label: String) { SYSTEM("Sistem"), LIGHT("Açık"), DARK("Koyu") }

class Settings(context: Context) {
    private val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

    private var themeState by mutableStateOf(
        ThemeChoice.entries.find { it.name == prefs.getString("theme", null) } ?: ThemeChoice.SYSTEM,
    )
    var theme: ThemeChoice
        get() = themeState
        set(value) { themeState = value; prefs.edit { putString("theme", value.name) } }

    private var fingerState by mutableStateOf(prefs.getBoolean("fingerDraws", false))
    var fingerDraws: Boolean
        get() = fingerState
        set(value) { fingerState = value; prefs.edit { putBoolean("fingerDraws", value) } }
}
