package com.moecard.watch.query.net

import com.moecard.watch.net.AuthException
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class HomeRosterTest {
    private fun rows() = JSONArray(List(100){mapOf("username" to "p"+it,"pt" to 2000-it)})
    private fun ok()=readHomeRoster(200){
        JSONObject("""{"people":[{"player":"test","rank":1,"points":1800,"deck_type":"甲"}],"deck_pie":{"outer":[{"name":"甲","image":12}]}}""")
    }
    @Test fun serverWinsWithoutCallingOfficial() {
        val result=runBlocking {loadRoster({ok()},{error("unexpected")},{fail()})}
        assertFalse(result.official)
        assertEquals(12L,result.images["甲"])
    }
    @Test fun unavailableFallsBackImmediately(){
        val result=runBlocking {loadRoster({readHomeRoster(503){null}},{officialStandings(rows())},{fail()})}
        assertTrue(result.official)
        assertTrue(result.note.contains("503"))
        assertEquals(100,result.data.people.size)
        assertEquals(100,result.data.people.last().rank)
        assertTrue(result.data.people.all{it.deckType==null && !it.observed})
    }
    @Test fun slowServiceReplacesPreview(){
        var shown=false
        val r=runBlocking{loadRoster({delay(150);ok()},{officialStandings(rows())},{shown=it.official},1)}
        assertTrue(shown);assertFalse(r.official)
    }
    @Test fun authErrorsRemainVisible(){
        assertThrows(AuthException::class.java){runBlocking{loadRoster({readHomeRoster(401){null}},{error("unexpected")},{})}}
        assertThrows(RosterDenied::class.java){runBlocking{loadRoster({readHomeRoster(403){null}},{error("unexpected")},{})}}
    }
    @Test fun rejectIncompleteUnsortedOrDuplicate(){
        assertThrows(IllegalArgumentException::class.java){officialStandings(JSONArray())}
        assertThrows(IllegalArgumentException::class.java){officialStandings(rows().apply{getJSONObject(3).put("pt",5000)})}
        assertThrows(IllegalArgumentException::class.java){officialStandings(rows().apply{getJSONObject(4).put("username","p1")})}
    }
    @Test fun bothFailedHasReason(){
        val e=assertThrows(RosterProblem::class.java){runBlocking{loadRoster({readHomeRoster(503){null}},{error("down")},{})}}
        assertTrue(e.message.orEmpty().contains("503"))
    }
}
