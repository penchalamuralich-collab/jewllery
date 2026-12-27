// ======================================
// SRI ANANDHA JEWELERS
// MAIN JAVASCRIPT
// ======================================


// 1. MOBILE NAVIGATION

document.addEventListener("DOMContentLoaded", function () {

    const menuButton = document.querySelector(".menu-toggle");
    const navLinks = document.querySelector(".nav-links");

    if (menuButton && navLinks) {
        menuButton.addEventListener("click", function () {
            navLinks.classList.toggle("active");
        });
    }


    // 2. AUTO HIDE FLASH MESSAGES

    const flashMessages = document.querySelectorAll(
        ".flash, .alert"
    );

    flashMessages.forEach(function (message) {
        setTimeout(function () {
            message.style.transition = "opacity 0.5s";
            message.style.opacity = "0";

            setTimeout(function () {
                message.remove();
            }, 500);

        }, 4000);
    });


    // 3. IMAGE LOADING FALLBACK

    const images = document.querySelectorAll("img");

    images.forEach(function (image) {
        image.addEventListener("error", function () {
            image.style.display = "none";
        });
    });


    // 4. PASSWORD SHOW / HIDE

    const passwordButtons = document.querySelectorAll(
        ".toggle-password"
    );

    passwordButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const input = button.parentElement.querySelector(
                "input"
            );

            if (!input) return;

            if (input.type === "password") {
                input.type = "text";
                button.textContent = "Hide";
            } else {
                input.type = "password";
                button.textContent = "Show";
            }

        });

    });


    // 5. REGISTRATION PASSWORD VALIDATION

    const registerForm = document.querySelector(
        "#registerForm"
    );

    if (registerForm) {

        registerForm.addEventListener("submit", function (event) {

            const password = registerForm.querySelector(
                '[name="password"]'
            );

            const confirmPassword = registerForm.querySelector(
                '[name="confirm_password"]'
            );

            if (password && confirmPassword) {

                if (password.value.length < 6) {
                    event.preventDefault();
                    alert("Password must contain at least 6 characters.");
                    return;
                }

                if (password.value !== confirmPassword.value) {
                    event.preventDefault();
                    alert("Passwords do not match.");
                }

            }

        });

    }


    // 6. ADD TO CART CONFIRMATION

    const cartForms = document.querySelectorAll(
        ".add-cart-form"
    );

    cartForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Do you want to add this jewellery to your cart?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // 7. REMOVE ITEM CONFIRMATION

    const removeForms = document.querySelectorAll(
        ".remove-confirm"
    );

    removeForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to remove this item?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // 8. QUIZ ANSWER VALIDATION

    const quizForm = document.querySelector(
        "#quizForm"
    );

    if (quizForm) {

        quizForm.addEventListener("submit", function (event) {

            const questions = quizForm.querySelectorAll(
                ".quiz-question"
            );

            for (let i = 0; i < questions.length; i++) {

                const selected = questions[i].querySelector(
                    'input[type="radio"]:checked'
                );

                if (!selected) {
                    event.preventDefault();

                    alert(
                        "Please answer all quiz questions. Question " +
                        (i + 1) + " is unanswered."
                    );

                    questions[i].scrollIntoView({
                        behavior: "smooth",
                        block: "center"
                    });

                    return;
                }

            }

        });

    }


    // 9. COUPON COPY BUTTON

    const copyButtons = document.querySelectorAll(
        ".copy-coupon"
    );

    copyButtons.forEach(function (button) {

        button.addEventListener("click", async function () {

            const couponCode = button.dataset.coupon;

            if (!couponCode) return;

            try {

                await navigator.clipboard.writeText(couponCode);

                const oldText = button.textContent;
                button.textContent = "Copied!";

                setTimeout(function () {
                    button.textContent = oldText;
                }, 2000);

            } catch (error) {

                alert("Please copy this coupon manually: " + couponCode);

            }

        });

    });


    // 10. CHECKOUT FORM VALIDATION

    const checkoutForm = document.querySelector(
        "#checkoutForm"
    );

    if (checkoutForm) {

        checkoutForm.addEventListener("submit", function (event) {

            const phone = checkoutForm.querySelector(
                '[name="phone"]'
            );

            const pincode = checkoutForm.querySelector(
                '[name="pincode"]'
            );

            if (phone && !/^[0-9]{10}$/.test(phone.value.trim())) {
                event.preventDefault();
                alert("Please enter a valid 10-digit phone number.");
                phone.focus();
                return;
            }

            if (pincode && !/^[0-9]{6}$/.test(pincode.value.trim())) {
                event.preventDefault();
                alert("Please enter a valid 6-digit pincode.");
                pincode.focus();
            }

        });

    }


    // 11. SCROLL TO TOP

    const scrollButton = document.querySelector(
        "#scrollTop"
    );

    if (scrollButton) {

        window.addEventListener("scroll", function () {
            scrollButton.style.display =
                window.scrollY > 300 ? "block" : "none";
        });

        scrollButton.addEventListener("click", function () {
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
        });

    }

});


// ======================================
// END OF JAVASCRIPT
// ======================================
const menuToggle = document.getElementById("menuToggle");
const navbar = document.getElementById("navbar");

if (menuToggle && navbar) {
    menuToggle.addEventListener("click", function () {
        navbar.classList.toggle("active");
    });
}