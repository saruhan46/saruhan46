package com.saruhan.ajanda

import android.content.Context
import android.content.res.Configuration
import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.LaunchedEffect
import com.saruhan.ajanda.ui.AppRoot
import com.saruhan.ajanda.ui.isDark

class MainActivity : ComponentActivity() {
    /** Has the system's own parts, such as the calendar, and the writing direction follow the app's language. */
    override fun attachBaseContext(base: Context) {
        super.attachBaseContext(base)
        applyOverrideConfiguration(Configuration().apply {
            fontScale = 0f // Left as the user has it.
            setLocale((base.applicationContext as AjandaApp).settings.language.locale)
        })
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val app = application as AjandaApp
        setContent {
            val dark = app.settings.theme.isDark()
            LaunchedEffect(dark) {
                val bars = SystemBarStyle.auto(Color.TRANSPARENT, Color.TRANSPARENT) { dark }
                enableEdgeToEdge(bars, bars)
            }
            AppRoot(app.repository, app.settings, app.editors, app.web)
        }
    }
}
