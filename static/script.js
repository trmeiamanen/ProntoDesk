
// Find the description box and the counter text on the page
const box = document.getElementById('description');
const counter = document.getElementById('counter');



// Only run if both are on this page
if (box && counter) {

    // Update the counter text
    function updateCounter() {
        const length = box.value.length;
        counter.textContent = length + ' / 500';

        // Turn the counter red when close to the limit
        if (length >= 450) {
            counter.style.color = 'red';
        } else {
            counter.style.color = '';
        }
    }

    // Run it every time the user types
    box.addEventListener('input', updateCounter);

    // Run it once when the page loads (shows the right count on the edit page)
    updateCounter();



    // ---- Email validation ----
const form = document.querySelector('form');
const emailBox = document.getElementById('email');

// Only run if this page has a form with an email box
if (form && emailBox) {

    form.addEventListener('submit', function (event) {
        const email = emailBox.value.trim();
        const atPosition = email.indexOf('@');
        const dotPosition = email.lastIndexOf('.');

        // Rules: an @ that isn't first, and a . somewhere after the @ that isn't last
        const isValid = atPosition > 0 &&
                        dotPosition > atPosition + 1 &&
                        dotPosition < email.length - 1;

        if (!isValid) {
            event.preventDefault();   // stop the form being sent
            alert('Please enter a valid email address, e.g. name@example.com');
            emailBox.focus();         // put the cursor back in the email box
        }
    });
}
}