package com.vinuma.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Night = Color(0xFF07111F)
private val Panel = Color(0xFF101E30)
private val Cyan = Color(0xFF63D9F5)
private val Purple = Color(0xFF9A8CFF)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(
                    background = Night,
                    surface = Panel,
                    primary = Cyan,
                    secondary = Purple
                )
            ) {
                VinumaHome()
            }
        }
    }
}

private data class ChatLine(val text: String, val fromUser: Boolean)

@Composable
private fun VinumaHome() {
    var draft by remember { mutableStateOf("") }
    var voicePreview by remember { mutableStateOf(false) }
    val messages = remember {
        mutableStateListOf(
            ChatLine("Hello. I'm VINUMA. Your personal AI space is ready.", false),
            ChatLine("Chat is currently a visual preview. The secure AI backend will be connected next.", false)
        )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(listOf(Color(0xFF0B1B31), Night, Color(0xFF090D19)))
            )
            .padding(horizontal = 18.dp, vertical = 14.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Column {
                Text("VINUMA", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold)
                Text("PERSONAL AI", color = Cyan, fontSize = 10.sp, letterSpacing = 3.sp)
            }
            Text("● PRIVATE MODE", color = Color(0xFF8FE0B5), fontSize = 10.sp)
        }

        Spacer(Modifier.height(18.dp))

        Box(
            modifier = Modifier
                .fillMaxWidth()
                .background(Panel.copy(alpha = 0.88f), RoundedCornerShape(24.dp))
                .padding(vertical = 18.dp),
            contentAlignment = Alignment.Center
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Box(
                    modifier = Modifier
                        .size(94.dp)
                        .background(
                            Brush.radialGradient(listOf(Cyan.copy(alpha = 0.38f), Purple.copy(alpha = 0.12f), Panel)),
                            CircleShape
                        ),
                    contentAlignment = Alignment.Center
                ) {
                    Box(
                        modifier = Modifier
                            .size(56.dp)
                            .background(Cyan.copy(alpha = 0.16f), CircleShape),
                        contentAlignment = Alignment.Center
                    ) {
                        Text("V", color = Color.White, fontSize = 30.sp, fontWeight = FontWeight.Bold)
                    }
                }
                Spacer(Modifier.height(10.dp))
                Text(if (voicePreview) "VOICE MODE PREVIEW" else "YOUR AI COMPANION", color = Color.White, fontWeight = FontWeight.SemiBold)
                Text("Ready when you are", color = Color.LightGray, fontSize = 12.sp)
                Spacer(Modifier.height(12.dp))
                Button(
                    onClick = { voicePreview = !voicePreview },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF1B3850))
                ) {
                    Text(if (voicePreview) "Close voice preview" else "◉  Open voice mode", color = Cyan)
                }
            }
        }

        Spacer(Modifier.height(18.dp))
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text("CONVERSATION", color = Color.White, fontWeight = FontWeight.Bold, letterSpacing = 1.sp)
            Text("Prototype 0.1", color = Color.Gray, fontSize = 11.sp)
        }
        Spacer(Modifier.height(8.dp))

        LazyColumn(
            modifier = Modifier.weight(1f).fillMaxWidth(),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(messages) { line ->
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = if (line.fromUser) Arrangement.End else Arrangement.Start
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth(0.88f)
                            .background(
                                if (line.fromUser) Color(0xFF16415A) else Panel,
                                RoundedCornerShape(18.dp)
                            )
                            .padding(14.dp)
                    ) {
                        Text(line.text, color = Color.White, fontSize = 14.sp)
                    }
                }
            }
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .background(Panel, RoundedCornerShape(22.dp))
                .padding(horizontal = 14.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            BasicTextField(
                value = draft,
                onValueChange = { draft = it },
                modifier = Modifier.weight(1f),
                singleLine = true,
                textStyle = MaterialTheme.typography.bodyMedium.copy(color = Color.White),
                decorationBox = { inner ->
                    Box {
                        if (draft.isEmpty()) {
                            Text("Message VINUMA…", color = Color.Gray, fontSize = 14.sp)
                        }
                        inner()
                    }
                }
            )
            Button(
                onClick = {
                    if (draft.isNotBlank()) {
                        messages.add(ChatLine(draft.trim(), true))
                        messages.add(ChatLine("This is a UI prototype. Backend connection is the next milestone.", false))
                        draft = ""
                    }
                },
                enabled = draft.isNotBlank(),
                modifier = Modifier.padding(start = 8.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF17617A))
            ) {
                Text("Send", color = Color.White)
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(
            "Prototype only • AI replies and microphone are not connected yet",
            modifier = Modifier.align(Alignment.CenterHorizontally),
            color = Color.Gray,
            fontSize = 10.sp
        )
    }
}
