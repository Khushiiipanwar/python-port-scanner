// script.js
document.getElementById('scanButton').addEventListener('click', async () => {
    const target = document.getElementById('target').value;
    const startPort = document.getElementById('startPort').value;
    const endPort = document.getElementById('endPort').value;

    if (!target || !startPort || !endPort) {
        alert('Please fill in all fields.');
        return;
    }

    const resultText = document.getElementById('resultText');
    resultText.textContent = 'Scanning...';

    try {
        const response = await fetch('http://127.0.0.1:5000/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ target, startPort, endPort }),
        });

        const data = await response.json();
        resultText.textContent = data.result;
    } catch (error) {
        resultText.textContent = 'Error: Unable to perform the scan.';
    }
});