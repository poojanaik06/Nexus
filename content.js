// Listen for keyboard presses on the website
document.addEventListener('keydown', function(event) {
    
    // Check if the user pressed Alt + E
    if (event.altKey && event.key.toLowerCase() === 'e') {
        event.preventDefault(); // Stop default browser behavior
        
        let activeElement = document.activeElement;
        
        // Check if they are actually in a text box
        if (!activeElement || (activeElement.tagName !== 'TEXTAREA' && activeElement.tagName !== 'INPUT' && !activeElement.isContentEditable)) {
            alert("Click inside a text box and type something first!");
            return;
        }

        let roughText = activeElement.value || activeElement.innerText;
        
        if (!roughText.trim()) {
            alert("Please type a rough prompt first!");
            return;
        }

        // --- LOCAL LOGIC ENGINE (NO INTERNET REQUIRED) ---
        let lowerText = roughText.toLowerCase();
        let enhancedText = "";

        // CATEGORY 1: CODING & TECH
        if (lowerText.includes("code") || lowerText.includes("bug") || lowerText.includes("python") || lowerText.includes("react") || lowerText.includes("html") || lowerText.includes("script") || lowerText.includes("fix") || lowerText.includes("developer")) {
            enhancedText = `Act as an Expert Senior Software Engineer. I need you to accomplish the following task:

Task: "${roughText}"

Please follow these strict guidelines:
1. Write clean, production-ready, and highly optimized code.
2. Include inline comments explaining complex logic.
3. Point out any potential security vulnerabilities or edge cases.
4. Provide a brief step-by-step explanation of how the code works at the end.`;
        } 
        
        // CATEGORY 2: WRITING & EMAILS
        else if (lowerText.includes("write") || lowerText.includes("email") || lowerText.includes("essay") || lowerText.includes("blog") || lowerText.includes("post") || lowerText.includes("letter")) {
            enhancedText = `Act as a Professional Copywriter and Editor. I need you to write or refine the following:

Topic/Request: "${roughText}"

Please follow these strict guidelines:
1. Use a clear, engaging, and highly professional tone.
2. Format the output with clear headings, bullet points, and short paragraphs for maximum readability.
3. Ensure perfect grammar, active voice, and strong vocabulary.
4. If this is an email, include a clear subject line and a polite sign-off.`;
        } 
        
        // CATEGORY 3: STUDYING & EXPLAINING
        else if (lowerText.includes("explain") || lowerText.includes("learn") || lowerText.includes("study") || lowerText.includes("what is") || lowerText.includes("how to")) {
            enhancedText = `Act as an Expert Professor and Tutor. I need you to help me understand the following topic:

Topic: "${roughText}"

Please follow these strict guidelines:
1. Explain the concept simply, as if I am a beginner.
2. Provide a relatable real-world analogy to help it click in my mind.
3. Break down the core components into a bulleted list.
4. Do not use overly dense jargon unless you define it immediately.`;
        }

        // CATEGORY 4: GENERIC / PROBLEM SOLVING (Fallback if no keywords match)
        else {
            enhancedText = `Act as an Expert Consultant and Analyst. I need your comprehensive help with the following:

Request: "${roughText}"

Please provide a highly detailed, step-by-step response. Structure your answer logically, break down complex concepts into easy-to-understand parts, and provide real-world examples where helpful. Consider multiple perspectives before giving your final recommendation.`;
        }

        // --- INJECT THE GOLDEN PROMPT ---
        if (activeElement.value !== undefined) {
            activeElement.value = enhancedText;
        } else {
            activeElement.innerText = enhancedText;
        }
        
        // Trigger an "input" event so React sites (like ChatGPT/Gemini) notice the change
        activeElement.dispatchEvent(new Event('input', { bubbles: true }));
        activeElement.dispatchEvent(new Event('change', { bubbles: true }));
    }
});