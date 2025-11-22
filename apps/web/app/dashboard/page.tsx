"use client";
import { useState } from 'react';

export default function Dashboard() {
  const [file, setFile] = useState<File | null>(null);
  const [projectName, setProjectName] = useState('');
  const [status, setStatus] = useState('');
  const [plan, setPlan] = useState<any>(null);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !projectName) return;

    const formData = new FormData();
    formData.append('file', file);
    
    setStatus('Uploading & Analyzing...');
    
    try {
      // Using the Next.js API route proxy or direct URL if configured
      const res = await fetch(`http://localhost:8000/projects/deploy?project_name=${projectName}`, {
        method: 'POST',
        body: formData,
      });
      
      const data = await res.json();
      setStatus(`Status: ${data.status}`);
      setPlan(data.plan);
    } catch (err) {
      console.error(err);
      setStatus('Error deploying project');
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800">AI Hosting Dashboard</h1>
      </header>

      <main className="max-w-4xl mx-auto grid gap-8 md:grid-cols-2">
        
        {/* Deploy Section */}
        <div className="bg-white p-6 rounded-xl shadow-md">
          <h2 className="text-xl font-semibold mb-4">New Project</h2>
          <form onSubmit={handleUpload} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Project Name</label>
              <input 
                type="text" 
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2 border"
                placeholder="my-awesome-app"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Source Code (Zip)</label>
              <input 
                type="file" 
                accept=".zip"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="mt-1 block w-full"
              />
            </div>
            <button 
              type="submit"
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition"
            >
              Deploy with AI
            </button>
          </form>
          {status && (
            <div className="mt-4 p-3 bg-blue-50 text-blue-700 rounded-md">
              {status}
            </div>
          )}
        </div>

        {/* Status / Plan Section */}
        <div className="bg-white p-6 rounded-xl shadow-md">
          <h2 className="text-xl font-semibold mb-4">Deployment Plan</h2>
          {plan ? (
            <div className="space-y-2 text-sm">
              <div className="grid grid-cols-2 gap-2">
                <span className="font-medium text-gray-500">Runtime:</span>
                <span>{plan.runtime}</span>
                
                <span className="font-medium text-gray-500">Port:</span>
                <span>{plan.port}</span>
                
                <span className="font-medium text-gray-500">Install:</span>
                <code className="bg-gray-100 p-1 rounded">{plan.install_cmd}</code>
                
                <span className="font-medium text-gray-500">Build:</span>
                <code className="bg-gray-100 p-1 rounded">{plan.build_cmd}</code>
                
                <span className="font-medium text-gray-500">Start:</span>
                <code className="bg-gray-100 p-1 rounded">{plan.start_cmd}</code>
              </div>
            </div>
          ) : (
            <p className="text-gray-500 italic">No active plan. Deploy a project to see the AI analysis.</p>
          )}
        </div>
      </main>
    </div>
  );
}

