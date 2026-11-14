
// Find the description box and the counter text on the page
const box = document.getElementById('description');
const counter = document.getElementById('counter');



// Only run if both are on this page
if (box && counter) {

    function updateCounter() {
        const length = box.value.length;
        counter.textContent = length + ' / 500';

        // Turn red when approaching the limit
        counter.style.color = length >= 450 ? 'red' : '';
    }

    box.addEventListener('input', updateCounter);

    // Initialize counter when opening an existing ticket
    updateCounter();
}


/* ==========================================
   Email validation
   ========================================== */

const form = document.querySelector('form');
const emailBox = document.getElementById('email');

if (form && emailBox) {

    // Remove the error highlight when the user edits the email
    emailBox.addEventListener('input', function () {
        emailBox.classList.remove('input-error');
        emailBox.removeAttribute('aria-invalid');
    });

    form.addEventListener('submit', function (event) {

        const email = emailBox.value.trim();

        // Require a conventional email format:
        // name@domain.extension
        const emailPattern = /^[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+$/;

        if (!emailPattern.test(email)) {
            event.preventDefault();

            // Highlight the email textbox
            emailBox.classList.add('input-error');
            emailBox.setAttribute('aria-invalid', 'true');

            showError(
                'Please enter a valid email address, e.g. name@example.com.',
                'Invalid email address'
            );
        }
    });
}


/* ==========================================
   Reusable error dialog
   ========================================== */

function showError(message, title = 'Error') {
    const dialog = document.getElementById('errorDialog');

    if (!dialog) {
        console.error('Error dialog not found:', message);
        return;
    }

    document.getElementById('errorTitle').textContent = title;
    document.getElementById('errorMessage').textContent = message;

    dialog.showModal();
}

// Close the error dialog
const errorDialog = document.getElementById('errorDialog');
const closeErrorButton = document.getElementById('closeErrorDialog');

if (errorDialog && closeErrorButton) {
    closeErrorButton.addEventListener('click', function () {
        errorDialog.close();

        // Return to the invalid email field
        if (emailBox && emailBox.classList.contains('input-error')) {
            emailBox.focus();
        }
    });
}
