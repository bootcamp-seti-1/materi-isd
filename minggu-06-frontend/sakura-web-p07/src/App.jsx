import { useEffect, useState } from "react";
import { getProjects, getTasks } from "./api";
import TaskItem from "./components/TaskItem";
import "./App.css";

export default function App() {
  const [projects, setProjects] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(e.message));
    getTasks({ limit: 100 })
      .then(setTasks)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  function ubahStatus(id, statusBaru) {
    setTasks(tasks.map((t) => (t.id === id ? { ...t, status: statusBaru } : t)));
  }

  function hapus(id) {
    setTasks(tasks.filter((t) => t.id !== id));
  }

  function namaProject(id) {
    return projects.find((p) => p.id === id)?.name ?? `Project ${id}`;
  }

  const sisa = tasks.filter((t) => t.status !== "done").length;

  return (
    <main className="halaman">
      <h1>Sakura Tasks</h1>
      {loading && <p className="info">Memuat tugas…</p>}
      {error && <p className="error">⚠ {error}</p>}
      {!loading && !error && (
        <>
          <p className="subjudul">{sisa} tugas belum selesai</p>
          <ul className="daftar">
            {tasks.map((t) => (
              <TaskItem
                key={t.id}
                task={t}
                namaProject={namaProject(t.project_id)}
                onUbahStatus={ubahStatus}
                onHapus={hapus}
              />
            ))}
          </ul>
        </>
      )}
    </main>
  );
}
