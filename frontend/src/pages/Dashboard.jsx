import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import api from '../api/axios';

const MAX_FILE_SIZE_MB = 5;
const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024;
const ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.pdf'];

export default function Dashboard() {
  const { user } = useAuth();
  const [notes, setNotes] = useState([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [editingId, setEditingId] = useState(null);
  const [file, setFile] = useState(null);
  const [fileError, setFileError] = useState('');
  const [submitError, setSubmitError] = useState('');

  const fetchNotes = async () => {
    try {
      const response = await api.get('/notes/');
      setNotes(response.data);
    } catch (error) {
      console.error("Error fetching notes", error);
    }
  };

  useEffect(() => {
    fetchNotes();
  }, []);

  /**
   * Frontend file validation — first line of defense.
   * The backend serializer re-validates everything independently.
   */
  const handleFileChange = (e) => {
    setFileError('');
    const selected = e.target.files[0];
    if (!selected) { setFile(null); return; }

    // 1. Size check
    if (selected.size > MAX_FILE_SIZE_BYTES) {
      setFileError(
        `File too large: ${(selected.size / (1024 * 1024)).toFixed(1)} MB. Maximum is ${MAX_FILE_SIZE_MB} MB.`
      );
      e.target.value = '';
      setFile(null);
      return;
    }

    // 2. Extension whitelist
    const ext = '.' + selected.name.split('.').pop().toLowerCase();
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      setFileError(
        `Extension "${ext}" is not allowed. Only ${ALLOWED_EXTENSIONS.join(', ')} are accepted.`
      );
      e.target.value = '';
      setFile(null);
      return;
    }

    setFile(selected);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitError('');
    if (!title.trim() || !content.trim()) return;
    if (fileError) return; // Block submit if file validation failed

    try {
      if (editingId) {
        // For edits we use JSON (no file change during edit for simplicity)
        await api.put(`/notes/${editingId}/`, { title, content });
      } else {
        // For creates: use FormData so the file is sent as multipart/form-data
        const formData = new FormData();
        formData.append('title', title);
        formData.append('content', content);
        if (file) {
          formData.append('file_attachment', file);
        }
        await api.post('/notes/', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
      }

      setTitle('');
      setContent('');
      setEditingId(null);
      setFile(null);
      setFileError('');
      // Reset file input
      const fileInput = document.getElementById('file-attachment-input');
      if (fileInput) fileInput.value = '';
      fetchNotes();
    } catch (error) {
      // Surface backend validation errors to the user
      const data = error?.response?.data;
      if (data?.file_attachment) {
        setFileError(Array.isArray(data.file_attachment) ? data.file_attachment[0] : data.file_attachment);
      } else {
        setSubmitError('Failed to save note. Please try again.');
      }
      console.error("Error saving note", error);
    }
  };

  const handleDelete = async (id) => {
    try {
      await api.delete(`/notes/${id}/`);
      fetchNotes();
    } catch (error) {
      console.error("Error deleting note", error);
    }
  };

  const handleEdit = (note) => {
    setTitle(note.title);
    setContent(note.content);
    setEditingId(note.id);
    setFile(null);
    setFileError('');
    setSubmitError('');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>Your Secure Notes</h1>
        <p style={{ color: 'var(--text-secondary)' }}>All data is safely sanitized on the backend.</p>
      </div>

      {(user.role === 'EDITOR' || user.role === 'ADMIN') && (
        <form onSubmit={handleSubmit} className="glass-panel animate-fade-in" style={{ marginBottom: '3rem' }}>
          <h3 style={{ marginBottom: '1rem' }}>{editingId ? 'Edit Note' : 'Create New Note'}</h3>

          <input
            type="text"
            placeholder="Note Title"
            className="glass-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            style={{ marginBottom: '1rem' }}
            required
            maxLength={255}
          />
          <textarea
            placeholder="Note Content"
            className="glass-input"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            style={{ marginBottom: '1rem', minHeight: '150px', resize: 'vertical' }}
            required
            maxLength={10000}
          />

          {/* File Attachment — only shown when creating a new note */}
          {!editingId && (
            <div style={{ marginBottom: '1rem' }}>
              <label
                htmlFor="file-attachment-input"
                style={{ display: 'block', marginBottom: '0.4rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}
              >
                Attach File <span style={{ opacity: 0.6 }}>(optional · jpg, jpeg, png, pdf · max 5 MB)</span>
              </label>
              <input
                id="file-attachment-input"
                type="file"
                accept=".jpg,.jpeg,.png,.pdf"
                className="glass-input"
                onChange={handleFileChange}
                style={{ paddingTop: '0.5rem', cursor: 'pointer' }}
              />
              {/* Frontend validation error */}
              {fileError && (
                <p style={{
                  marginTop: '0.4rem',
                  color: '#ff6b6b',
                  fontSize: '0.85rem',
                  background: 'rgba(255,107,107,0.1)',
                  padding: '0.4rem 0.7rem',
                  borderRadius: '6px',
                  border: '1px solid rgba(255,107,107,0.3)'
                }}>
                  ⚠ {fileError}
                </p>
              )}
            </div>
          )}

          {/* General submit error */}
          {submitError && (
            <p style={{ marginBottom: '0.8rem', color: '#ff6b6b', fontSize: '0.85rem' }}>
              ⚠ {submitError}
            </p>
          )}

          <div style={{ display: 'flex', gap: '1rem' }}>
            <button type="submit" className="btn btn-primary" disabled={!!fileError}>
              {editingId ? 'Update Note' : 'Save Note'}
            </button>
            {editingId && (
              <button
                type="button"
                className="btn btn-danger"
                onClick={() => { setEditingId(null); setTitle(''); setContent(''); }}
                style={{ backgroundColor: 'var(--bg-dark)' }}
              >
                Cancel
              </button>
            )}
          </div>
        </form>
      )}

      <div className="notes-grid">
        {notes.length === 0 ? (
          <p style={{ color: 'var(--text-secondary)' }}>No notes found. Create one above!</p>
        ) : (
          notes.map(note => (
            <div key={note.id} className="glass-panel note-card animate-fade-in">
              <h3 style={{ marginBottom: '0.5rem', wordBreak: 'break-word' }}>
                {/* STRICT XSS DEFENSE: Data Binding automatically escapes HTML */}
                {note.title}
              </h3>
              <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                {note.content}
              </p>

              {/* Display file attachment link if present */}
              {note.file_attachment && (
                <p style={{ marginBottom: '1rem', fontSize: '0.85rem' }}>
                  📎{' '}
                  <a
                    href={note.file_attachment}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ color: 'var(--accent-primary)' }}
                  >
                    View Attachment
                  </a>
                </p>
              )}

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.8rem', color: 'rgba(255,255,255,0.4)' }}>
                  {new Date(note.updated_at).toLocaleDateString()}
                </span>
                {(user.role === 'EDITOR' || user.role === 'ADMIN') && (
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button onClick={() => handleEdit(note)} className="btn btn-primary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>Edit</button>
                    <button onClick={() => handleDelete(note.id)} className="btn btn-danger" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>Delete</button>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
