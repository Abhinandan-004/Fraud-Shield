package com.fraudshield.app.ui

import android.content.ClipboardManager
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.fraudshield.app.R
import com.fraudshield.app.ui.theme.*

@Composable
fun Dash(vm: ScanVm, go: (Int) -> Unit) {
    val ctx = LocalContext.current
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Image(painterResource(R.drawable.logo), null, Modifier.size(34.dp))
            Spacer(Modifier.width(8.dp))
            Text("FraudShield", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Navy)
        }
        Spacer(Modifier.height(28.dp))
        Text(
            "Scan & Secure\nYour Digital Life",
            fontSize = 30.sp,
            lineHeight = 36.sp,
            fontWeight = FontWeight.Bold,
            color = Navy,
            textAlign = TextAlign.Center
        )
        Spacer(Modifier.height(6.dp))
        Text("Keep your emails and browsing safe", color = Grey)
        Spacer(Modifier.height(32.dp))

        Box(Modifier.size(250.dp).border(1.dp, Color(0x3322B8CF), CircleShape), Alignment.Center) {
            Box(
                Modifier
                    .size(210.dp)
                    .clip(CircleShape)
                    .background(Brush.radialGradient(listOf(Color.White, Color(0xFFCDEFF2))))
                    .border(4.dp, Color(0x6622B8CF), CircleShape)
                    .clickable {
                        val cm = ctx.getSystemService(ClipboardManager::class.java)
                        val t = cm.primaryClip?.getItemAt(0)?.coerceToText(ctx)?.toString()
                        if (!t.isNullOrBlank()) vm.load(t)
                        go(1)
                    },
                Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Image(painterResource(R.drawable.logo), null, Modifier.size(100.dp))
                    Spacer(Modifier.height(6.dp))
                    Text("TAP TO SCAN", fontSize = 13.sp, color = Grey, letterSpacing = 1.sp)
                }
            }
        }
        Spacer(Modifier.height(6.dp))
        Text("Copy an email first, then tap", fontSize = 12.sp, color = Grey)
        Spacer(Modifier.height(24.dp))

        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Tile("Email Scanner", "Scanned ${vm.log.size}", Icons.Default.Email, CardBlue, Blue, Modifier.weight(1f)) { go(1) }
            Tile("Website Shield", "Coming soon", Icons.Default.Lock, CardGreen, Color(0xFF2E7D32), Modifier.weight(1f)) {}
        }
    }
}

@Composable
fun Tile(t: String, s: String, ic: ImageVector, bg: Color, tint: Color, m: Modifier, onClick: () -> Unit) {
    Column(
        m.clip(RoundedCornerShape(18.dp)).background(bg).clickable(onClick = onClick).padding(16.dp)
    ) {
        Icon(ic, null, tint = tint, modifier = Modifier.size(30.dp))
        Spacer(Modifier.height(18.dp))
        Text(t, fontWeight = FontWeight.SemiBold, color = Navy)
        Text(s, fontSize = 12.sp, color = Grey)
    }
}