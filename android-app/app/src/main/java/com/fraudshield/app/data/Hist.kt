package com.fraudshield.app.data

import android.content.Context
import com.google.gson.Gson

data class Item(
    val t: Long,
    val preview: String,
    val sender: String,
    val verdict: String,
    val ph: Double
)

class Hist(ctx: Context) {
    private val sp = ctx.getSharedPreferences("hist", Context.MODE_PRIVATE)
    private val g = Gson()

    fun all(): List<Item> {
        val s = sp.getString("items", null) ?: return emptyList()
        return g.fromJson(s, Array<Item>::class.java).toList()
    }

    fun add(i: Item) {
        val l = (listOf(i) + all()).take(50)
        sp.edit().putString("items", g.toJson(l)).apply()
    }

    fun clear() {
        sp.edit().remove("items").apply()
    }
}