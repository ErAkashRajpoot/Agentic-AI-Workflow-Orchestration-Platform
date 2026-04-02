import React, { useState, useEffect } from 'react'

const MAIN_BACKEND = import.meta.env.VITE_MAIN_BACKEND || "http://localhost:5005"

export default function ApiKeyGate({ children }) {
    const [apiKey, setApiKey] = useState('')
    const [isValid, setIsValid] = useState(false)
    const [checking, setChecking] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        const params = new URLSearchParams(window.location.search)
        const key = params.get('api_key')
        if (key) {
            setApiKey(key)
            validateKey(key)
        } else {
            setChecking(false)
        }
    }, [])

    const validateKey = async (key) => {
        setChecking(true)
        setError('')
        try {
            const res = await fetch(`${MAIN_BACKEND}/auth/validate-key`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ api_key: key })
            })
            const data = await res.json()
            if (data.valid) {
                setIsValid(true)
            } else {
                setError('Invalid or revoked API key.')
                setIsValid(false)
            }
        } catch {
            setError('Cannot connect to server. Please try again.')
        }
        setChecking(false)
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        if (apiKey.trim()) validateKey(apiKey.trim())
    }

    if (checking) {
        return (
            <div style={styles.gate}>
                <div style={styles.card}>
                    <div style={styles.spinner}></div>
                    <p style={styles.text}>Validating API key...</p>
                </div>
            </div>
        )
    }

    if (isValid) return children

    return (
        <div style={styles.gate}>
            <div style={styles.card}>
                <h1 style={styles.title}>🤖 Agents</h1>
                <p style={styles.subtitle}>Enter your API key to access the Agent platform.</p>
                <form onSubmit={handleSubmit}>
                    <input
                        type="text"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        placeholder="Paste your API key here..."
                        style={styles.input}
                        autoFocus
                    />
                    <button type="submit" style={styles.button}>
                        Access Portal
                    </button>
                </form>
                {error && <p style={styles.error}>{error}</p>}
            </div>
        </div>
    )
}

const styles = {
    gate: {
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '100vh',
        background: '#f8fafc',
        fontFamily: 'Inter, Arial, sans-serif'
    },
    card: {
        background: '#fff',
        borderRadius: '16px',
        padding: '40px',
        width: '100%',
        maxWidth: '420px',
        boxShadow: '0 4px 24px rgba(0,0,0,0.08)',
        textAlign: 'center',
        border: '1px solid #e2e8f0'
    },
    title: {
        fontSize: '24px',
        fontWeight: 700,
        color: '#1e293b',
        marginBottom: '8px'
    },
    subtitle: {
        color: '#64748b',
        fontSize: '14px',
        marginBottom: '24px'
    },
    input: {
        width: '100%',
        padding: '12px 16px',
        border: '1px solid #e2e8f0',
        borderRadius: '10px',
        fontSize: '14px',
        fontFamily: 'monospace',
        outline: 'none',
        boxSizing: 'border-box',
        transition: 'border-color 0.2s'
    },
    button: {
        width: '100%',
        marginTop: '12px',
        padding: '12px',
        border: 'none',
        borderRadius: '10px',
        background: '#3b82f6',
        color: '#fff',
        fontWeight: 600,
        fontSize: '14px',
        cursor: 'pointer'
    },
    error: {
        color: '#ef4444',
        fontSize: '13px',
        marginTop: '12px'
    },
    spinner: {
        width: '32px',
        height: '32px',
        border: '3px solid #e2e8f0',
        borderTopColor: '#3b82f6',
        borderRadius: '50%',
        animation: 'spin 0.8s linear infinite',
        margin: '0 auto 12px'
    },
    text: {
        color: '#64748b',
        fontSize: '14px'
    }
}
