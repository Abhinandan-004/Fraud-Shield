package com.fraudshield.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val Blue = Color(0xFF2F80ED)
val Navy = Color(0xFF0F2A5C)
val Grey = Color(0xFF6B7280)
val Bg1 = Color(0xFFEAF6FF)
val Bg2 = Color(0xFFFFFFFF)
val CardBlue = Color(0xFFE3EEFF)
val CardGreen = Color(0xFFE2F6E9)

private val cs = lightColorScheme(
    primary = Blue,
    onPrimary = Color.White,
    background = Bg2,
    surface = Color.White,
    onSurface = Navy,
    onBackground = Navy
)

@Composable
fun FraudShieldTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = cs, typography = Typography, content = content)
}