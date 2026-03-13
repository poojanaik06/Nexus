const SERVER_URL = "http://127.0.0.1:8000"; 

document.addEventListener('keydown', async function(event) {
    if (event.altKey && event.key.toLowerCase() === 'e') {
        event.preventDefault(); 
        
        let activeElement = document.activeElement;
        
        if (!activeElement || (activeElement.tagName !== 'TEXTAREA' && activeElement.tagName !== 'INPUT' && !activeElement.isContentEditable)) {
            return;
        }

        let roughText = activeElement.value || activeElement.innerText;
        if (!roughText.trim()) return;

        const originalText = roughText;
        
        // Visual loading indicator
        if (activeElement.value !== undefined) activeElement.value = "✨ Connecting to Python Dataset Engine...";
        else activeElement.innerText = "✨ Connecting to Python Dataset Engine...";

        try {
            // Fetch the prompt from your Python server
            const response = await fetch(`${SERVER_URL}/enhance`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ rough_prompt: roughText })
            });

            if (!response.ok) throw new Error("Network response was not ok");

            const data = await response.json();
            
            // Inject the Kaggle Dataset prompt into the text box!
            if (activeElement.value !== undefined) {
                activeElement.value = data.enhanced_prompt;
            } else {
                activeElement.innerText = data.enhanced_prompt;
            }
            
            activeElement.dispatchEvent(new Event('input', { bubbles: true }));
            activeElement.dispatchEvent(new Event('change', { bubbles: true }));

        } catch (error) {
            console.error("Error connecting to backend:", error);
            // Put original text back if Python server isn't running
            if (activeElement.value !== undefined) activeElement.value = originalText;
            else activeElement.innerText = originalText;
        }
    }
});