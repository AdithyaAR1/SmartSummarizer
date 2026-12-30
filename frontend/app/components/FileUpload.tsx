"use client";

import { useState } from "react";

type SummaryResponse = {
  summary: string;
  truncated: boolean;
};

// Each browser gets its own random ID, so visitors never see each other's files.
function visitorId(): string {
  const key = "smartsummarizer-visitor";
  try {
    const saved = localStorage.getItem(key);
    if (saved) return saved;
    const id = crypto.randomUUID();
    localStorage.setItem(key, id);
    return id;
  } catch {
    return crypto.randomUUID(); // storage is blocked: use an ID for this upload only
  }
}

// The API explains what went wrong in "detail"; fall back to a general message.
async function readError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body.detail === "string") return body.detail;
  } catch {}
  return "Something went wrong. Please try again.";
}

export default function FileUpload() {
  const API = process.env.NEXT_PUBLIC_API_BASE;

  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState<string | null>(null);
  const [truncated, setTruncated] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [slow, setSlow] = useState(false);

  async function handleUpload() {
    if (!API) {
      setError("The server address is not set. Add NEXT_PUBLIC_API_BASE and rebuild.");
      return;
    }

    if (!file) {
      setError("Please select a file first.");
      return;
    }

    setLoading(true);
    setError(null);
    setSummary(null);
    setTruncated(false);

    // The free server sleeps when idle, so the first upload can take a minute.
    const timer = setTimeout(() => setSlow(true), 6000);

    try {
      const user = visitorId();
      const formData = new FormData();
      formData.append("file", file);

      const uploadRes = await fetch(
        `${API}/upload?user_id=${user}`,
        { method: "POST", body: formData }
      );

      if (!uploadRes.ok) {
        setError(await readError(uploadRes));
        return;
      }

      const uploadData = await uploadRes.json();

      const summaryRes = await fetch(
        `${API}/summarize?user_id=${user}&document_id=${uploadData.document_id}`,
        { method: "POST" }
      );

      if (!summaryRes.ok) {
        setError(await readError(summaryRes));
        return;
      }

      const data: SummaryResponse = await summaryRes.json();

      setSummary(data.summary);
      setTruncated(data.truncated);

    } catch (err) {
      console.error(err);
      setError("The server could not be reached. Please try again in a minute.");
    } finally {
      clearTimeout(timer);
      setSlow(false);
      setLoading(false);
    }
  }

  return (
    <div className="bg-white p-8 rounded-2xl shadow-lg w-full max-w-2xl">
      <h2 className="text-2xl font-semibold mb-1">
        SmartSummarizer
      </h2>

      <p className="text-gray-600 mb-6">
        Upload PDFs, documents, audio, video, images, EPUBs — get a clean summary.
      </p>

      {/* File Picker */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Upload a file
        </label>

        <div className="flex items-center gap-4">
          {/* Hidden input */}
          <input
            id="file-upload"
            type="file"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="hidden"
          />

          {/* Button-style trigger */}
          <label
            htmlFor="file-upload"
            className="cursor-pointer bg-white border border-gray-300 px-4 py-2 rounded-lg text-sm font-medium hover:bg-gray-50 transition"
          >
            Choose file
          </label>

          {/* Filename */}
          <span className="text-sm text-gray-600 truncate max-w-xs">
            {file ? file.name : "No file selected"}
          </span>
        </div>
      </div>

      {/* Submit */}
      <button
        onClick={handleUpload}
        disabled={loading}
        className="w-full bg-black text-white py-3 rounded-xl hover:bg-gray-800 disabled:opacity-50 transition"
      >
        {loading ? "Analyzing…" : "Upload & Summarize"}
      </button>

      {loading && slow && (
        <p className="text-gray-600 mt-4 text-sm" role="status">
          The server is waking up. The first upload can take about a minute.
        </p>
      )}

      {/* Error */}
      {error && (
        <p className="text-red-600 mt-4 text-sm" role="alert">
          {error}
        </p>
      )}

      {/* Summary */}
      {summary && (
        <div className="mt-8 border-t pt-6">
          <h3 className="font-semibold text-lg mb-3">
            Summary
          </h3>

          <p className="whitespace-pre-wrap text-sm text-gray-700 leading-relaxed">
            {summary}
          </p>

          {truncated && (
            <p className="text-xs text-gray-500 mt-3">
              This file was long, so only the first 20,000 characters were summarized.
            </p>
          )}
        </div>
      )}
    </div>
  );
}
