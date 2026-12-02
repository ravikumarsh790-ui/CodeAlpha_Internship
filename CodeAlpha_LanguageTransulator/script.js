const source = document.getElementById("sourceLanguage");
const target = document.getElementById("targetLanguage");
const input = document.getElementById("inputText");
const output = document.getElementById("outputText");
const status = document.getElementById("status");
const translateButton = document.getElementById("translateButton");
const historyList = document.getElementById("historyList");

input.addEventListener("input", () => {
    document.getElementById("charCount").textContent =
        `${input.value.length} / 5000`;
});

translateButton.addEventListener("click", async () => {
    const text = input.value.trim();

    if (!text) {
        status.textContent = "Please enter text to translate.";
        return;
    }

    if (source.value === target.value) {
        output.textContent = text;
        status.textContent = "Both languages are the same.";
        return;
    }

    translateButton.disabled = true;
    translateButton.textContent = "Translating...";
    status.textContent = "Please wait...";

    try {
        const url = new URL(
            "https://api.mymemory.translated.net/get"
        );

        url.searchParams.set("q", text);
        url.searchParams.set(
            "langpair",
            `${source.value === "auto" ? "en" : source.value}|${target.value}`
        );

        const response = await fetch(url);
        const data = await response.json();

        if (!response.ok || data.responseStatus !== 200) {
            throw new Error("Translation service unavailable.");
        }

        const translated = data.responseData.translatedText;

        output.textContent = translated;
        status.textContent = "Translation completed!";

        if (historyList.textContent === "No translations yet.") {
            historyList.textContent = "";
        }

        const item = document.createElement("div");
        item.className = "history-item";
        item.textContent = `${text} → ${translated}`;
        historyList.prepend(item);

    } catch (error) {
        status.textContent = "Translation failed. Please try again.";
    } finally {
        translateButton.disabled = false;
        translateButton.textContent = "Translate";
    }
});

document.getElementById("swapButton").addEventListener("click", () => {
    if (source.value === "auto") {
        status.textContent = "Select a source language before swapping.";
        return;
    }

    const oldSource = source.value;
    source.value = target.value;
    target.value = oldSource;

    const oldText = input.value;
    input.value = output.textContent === "Translation will appear here..."
        ? ""
        : output.textContent;

    output.textContent = oldText || "Translation will appear here...";
    document.getElementById("charCount").textContent =
        `${input.value.length} / 5000`;
});

document.getElementById("clearButton").addEventListener("click", () => {
    input.value = "";
    output.textContent = "Translation will appear here...";
    status.textContent = "";
    document.getElementById("charCount").textContent = "0 / 5000";
});

document.getElementById("copyButton").addEventListener("click", async () => {
    const text = output.textContent;

    if (text === "Translation will appear here...") return;

    try {
        await navigator.clipboard.writeText(text);
        status.textContent = "Copied successfully!";
    } catch {
        status.textContent = "Unable to copy text.";
    }
});

document.getElementById("speakButton").addEventListener("click", () => {
    const text = output.textContent;

    if (text === "Translation will appear here...") return;

    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = target.value;
    speechSynthesis.speak(speech);
});