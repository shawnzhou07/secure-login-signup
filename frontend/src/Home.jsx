import './index.css'
import { useState, useEffect } from 'react'

function Home() {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [createdAt, setCreatedAt] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [errorMessage, setErrorMessage] = useState("");

    useEffect(() => {
        const token = localStorage.getItem('token');

        if (!token) {
            window.location.href = '/login';
            return;
        }

        const storedPassword = localStorage.getItem('user_password') || "";
        setPassword(storedPassword);

        fetchProfile(token);
    }, []);

    async function fetchProfile(token) {
        try {
            const response = await fetch('http://localhost:8000/me', {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (response.ok) {
                const data = await response.json();
                setUsername(data.username);
                setCreatedAt(data.created_at);
            } else {
                setErrorMessage("Failed to load profile.");
            }
        } catch (error) {
            setErrorMessage("Network error.");
            console.error('Fetch error:', error);
        }
    }

    function handleLogout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user_password');
        window.location.href = '/login';
    }

    return (
        <div className="container">
            <header>
                <h1>My Account</h1>
                <button onClick={handleLogout} style={{float: 'right'}}>Logout</button>
            </header>

            {errorMessage && <p className="error-message">{errorMessage}</p>}

            <div className="username-section">
                <label>Username:</label>
                <p className="profile-value">{username}</p>
            </div>

            <div className="password-section">
                <label>Password:</label>
                <div className="password-field">
                    <span className="profile-value">
                        {showPassword ? password : '•'.repeat(password.length || 8)}
                    </span>
                    <button
                        className="eye-button"
                        onClick={() => setShowPassword(!showPassword)}
                        title={showPassword ? "Hide password" : "Show password"}
                    >
                        {showPassword ? '🙈' : '👁'}
                    </button>
                </div>
            </div>

            <div className="created-at-section">
                <label>Account Created:</label>
                <p className="profile-value">{createdAt}</p>
            </div>
        </div>
    );
}

export default Home;
