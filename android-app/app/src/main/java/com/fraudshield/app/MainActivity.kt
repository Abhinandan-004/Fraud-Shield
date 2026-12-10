package com.fraudshield.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.fraudshield.app.ui.ScanScreen
import com.fraudshield.app.ui.theme.FraudShieldTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        enableEdgeToEdge()
        setContent {
            FraudShieldTheme {
                Surface(Modifier.fillMaxSize().safeDrawingPadding()) {
                    ScanScreen()
                }
            }
        }
    }
}