package com.fraudshield.app

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.fraudshield.app.ui.ScanScreen
import com.fraudshield.app.ui.ScanVm
import com.fraudshield.app.ui.theme.FraudShieldTheme
import com.fraudshield.app.ui.Home


class MainActivity : ComponentActivity() {
    private val vm: ScanVm by viewModels()

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        enableEdgeToEdge()
        if (b == null) handle(intent)
        setContent {
            FraudShieldTheme {
                Surface(Modifier.fillMaxSize()) {
                    Home(vm)
                }
            }
        }
    }

    override fun onNewIntent(i: Intent) {
        super.onNewIntent(i)
        handle(i)
    }

    private fun handle(i: Intent?) {
        val t = when (i?.action) {
            Intent.ACTION_SEND -> i.getStringExtra(Intent.EXTRA_TEXT)
            Intent.ACTION_PROCESS_TEXT ->
                i.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT)?.toString()
            else -> null
        }
        if (!t.isNullOrBlank()) vm.load(t)
    }
}