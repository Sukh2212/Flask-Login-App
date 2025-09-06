// Wait until DOM is ready
document.addEventListener("DOMContentLoaded", () => {
    console.log("JS Loaded ✅");

    // Contact Form Validation
    const contactForm = document.querySelector("#contact form");
    if (contactForm) {
        contactForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const name = contactForm.querySelector("input[type='text']").value.trim();
            const email = contactForm.querySelector("input[type='email']").value.trim();
            const message = contactForm.querySelector("textarea").value.trim();

            if (!name || !email || !message) {
                alert("⚠️ Please fill in all fields before submitting.");
                return;
            }

            alert(`✅ Thank you, ${name}! Your message has been sent.`);
            contactForm.reset();
        });
    }

    // Signup Form Validation
    const signupForm = document.querySelector("form[action*='signup']");
    if (signupForm) {
        signupForm.addEventListener("submit", (e) => {
            const name = signupForm.querySelector("input[name='name']").value.trim();
            const email = signupForm.querySelector("input[name='email']").value.trim();
            const password = signupForm.querySelector("input[name='password']").value.trim();

            if (!name || !email || !password) {
                alert("⚠️ All fields are required for signup.");
                e.preventDefault();
            }
        });
    }

    // Login Form Validation
    const loginForm = document.querySelector("form[action*='login']");
    if (loginForm) {
        loginForm.addEventListener("submit", (e) => {
            const email = loginForm.querySelector("input[name='email']").value.trim();
            const password = loginForm.querySelector("input[name='password']").value.trim();

            if (!email || !password) {
                alert("⚠️ Both email and password are required.");
                e.preventDefault();
            }
        });
    }
});
