function playTaskRing() {
    // Browser ruxsat berganda developerga qisqa "qo'ng'iroq" signalini beradi.
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gain = audioContext.createGain();
    oscillator.type = 'sine';
    oscillator.frequency.value = 880;
    gain.gain.value = 0.08;
    oscillator.connect(gain);
    gain.connect(audioContext.destination);
    oscillator.start();
    setTimeout(() => {
        oscillator.stop();
        audioContext.close();
    }, 700);
}

document.addEventListener('DOMContentLoaded', () => {
    const ringPanel = document.querySelector('[data-ring="true"]');
    const ringButton = document.getElementById('ringButton');
    const sidebar = document.getElementById('workspaceSidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    if (ringPanel) {
        ringPanel.classList.add('ring-pulse');
    }
    if (ringButton) {
        ringButton.addEventListener('click', playTaskRing);
    }
    if (sidebar && sidebarToggle) {
        sidebarToggle.addEventListener('click', () => {
            sidebar.classList.toggle('is-open');
        });
    }
});
