const chatEl = document.getElementById("chat");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");
const statusEl = document.getElementById("status");

// local history (so backend can get context if you want)
const history = [];

function appendMessage(text, who="bot") {
  const div = document.createElement("div");
  div.className = "msg " + (who === "user" ? "user" : "bot");
  div.textContent = text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function setStatus(t) {
  statusEl.textContent = t || "";
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;
  appendMessage(text, "user");
  history.push({role: "user", content: text});
  inputEl.value = "";
  setStatus("Thinking...");

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history })
    });

    if (!res.ok) {
      const err = await res.json().catch(()=>({message: "unknown error"}));
      appendMessage("Error: " + (err.error || JSON.stringify(err)), "bot");
      setStatus("");
      return;
    }

    const data = await res.json();
    if (data.reply) {
      appendMessage(data.reply, "bot");
      history.push({role: "assistant", content: data.reply});
    } else {
      appendMessage("No reply from server.", "bot");
    }
  } catch (e) {
    appendMessage("Network error: " + e.message, "bot");
  } finally {
    setStatus("");
  }
}

sendBtn.addEventListener("click", sendMessage);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});