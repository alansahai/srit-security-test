// 1. Webcam Setup
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const context = canvas.getContext('2d');
let capturedImage = null;

// Start Camera
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => { video.srcObject = stream; })
    .catch(err => { console.error("Camera Error:", err); });

// Capture Button
document.getElementById('snap-btn').addEventListener('click', () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    capturedImage = canvas.toDataURL('image/jpeg');
    document.getElementById('photo-preview').src = capturedImage;
    document.getElementById('photo-preview').style.display = 'block';
    video.style.display = 'none';
});

// 2. Check Returning Visitor
async function checkVisitor() {
    const mobile = document.getElementById('mobile').value;
    if (mobile.length < 10) return;

    const res = await fetch(`/api/check_visitor?mobile=${mobile}`);
    const data = await res.json();

    if (data.found) {
        document.getElementById('name').value = data.name;
        document.getElementById('status-msg').innerText = "Welcome back! Name Autofilled.";
        document.getElementById('status-msg').style.color = "green";
    } else {
        document.getElementById('status-msg').innerText = "New Visitor";
        document.getElementById('status-msg').style.color = "blue";
    }
}

// 3. Generate Pass & Print (UPDATED)
async function generatePass() {
    const mobile = document.getElementById('mobile').value;
    const name = document.getElementById('name').value;
    const purpose = document.getElementById('purpose').value;

    if (!mobile || !name || !capturedImage) {
        alert("Please fill all details and capture a photo!");
        return;
    }

    // Send to Backend
    const response = await fetch('/api/entry', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ mobile, name, purpose, image: capturedImage })
    });

    const result = await response.json();

    if (result.status === 'success') {
        // Fill Ticket Data
        document.getElementById('ticket-name').innerText = name;
        document.getElementById('ticket-mobile').innerText = mobile;
        document.getElementById('ticket-purpose').innerText = purpose;
        document.getElementById('ticket-time').innerText = result.time;
        document.getElementById('ticket-date').innerText = new Date().toLocaleDateString();
        
        // --- THE FIX IS HERE ---
        const ticketPhoto = document.getElementById('ticket-photo');
        ticketPhoto.src = result.photo;

        // Wait for the image to fully load before printing
        ticketPhoto.onload = function() {
            window.print();
            
            // Reload page after printing (small delay to ensure print dialog opens)
            setTimeout(() => {
                location.reload();
            }, 500);
        };
        
    } else {
        alert("Error saving data: " + result.message);
    }
}

// 4. Mark Exit
async function markExit() {
    const mobile = document.getElementById('exit-mobile').value;
    const res = await fetch('/api/exit', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ mobile })
    });
    const data = await res.json();
    
    if (data.status === 'success') {
        alert(`Exit marked successfully at ${data.out_time}`);
        document.getElementById('exit-mobile').value = '';
    } else {
        alert(data.message);
    }
}

// Tab Switching
function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
    // Using event.target safely
    if (event && event.target) {
        event.target.classList.add('active');
    }
}