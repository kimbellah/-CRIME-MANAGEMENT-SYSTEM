document.addEventListener("DOMContentLoaded", function () {
    console.log("JavaScript is loaded successfully!");

    // Example: Add an event listener to a button (modify as needed)
    let testButton = document.getElementById("testButton");
    if (testButton) {
        testButton.addEventListener("click", function () {
            alert("Button clicked!");
        });
    }
});
