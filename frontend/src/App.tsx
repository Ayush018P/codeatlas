import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Activity, Search, FolderGit2, AlertTriangle, Database, Server, Component } from 'lucide-react'
import axios from 'axios'
import './index.css'

const API_URL = 'http://localhost:8000/api/v1'

function App() {
  const [repoPath, setRepoPath] = useState('')
  const [analyzing, setAnalyzing] = useState(false)
  const [analyzeResult, setAnalyzeResult] = useState<any>(null)
  
  const [nodeId, setNodeId] = useState('')
  const [querying, setQuerying] = useState(false)
  const [impactData, setImpactData] = useState<any>(null)
  const [error, setError] = useState('')

  const handleAnalyze = async () => {
    if (!repoPath) return;
    setAnalyzing(true);
    setError('');
    try {
      const res = await axios.post(`${API_URL}/analyze`, { repo_path: repoPath });
      setAnalyzeResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setAnalyzing(false);
    }
  }

  const handleBlastRadius = async () => {
    if (!nodeId) return;
    setQuerying(true);
    setError('');
    try {
      const res = await axios.get(`${API_URL}/blast-radius/${nodeId}`);
      setImpactData(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message);
      setImpactData(null);
    } finally {
      setQuerying(false);
    }
  }

  const getNodeIcon = (type: string) => {
    switch (type) {
      case 'SERVICE': return <Server size={16} className="text-blue-400" />
      case 'REPOSITORY': return <Database size={16} className="text-green-400" />
      case 'API_ROUTE': return <Activity size={16} className="text-purple-400" />
      default: return <Component size={16} className="text-gray-400" />
    }
  }

  return (
    <div className="min-h-screen p-8 max-w-6xl mx-auto flex flex-col gap-8">
      <motion.header 
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3 mb-4"
      >
        <div className="p-3 bg-indigo-500/10 rounded-xl border border-indigo-500/20 shadow-[0_0_15px_rgba(99,102,241,0.3)]">
          <Activity size={28} className="text-indigo-400" />
        </div>
        <div>
          <h1 className="text-3xl font-bold text-gradient">CodeAtlas</h1>
          <p className="text-sm text-[var(--text-secondary)]">Deterministic Graph Intelligence</p>
        </div>
      </motion.header>

      {error && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 flex items-center gap-2">
          <AlertTriangle size={18} />
          {error}
        </motion.div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <motion.div 
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-panel p-6 flex flex-col gap-4"
        >
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <FolderGit2 size={20} className="text-indigo-400" />
            1. Parse Repository
          </h2>
          <p className="text-sm text-[var(--text-secondary)] mb-2">
            Extract structural nodes and AST edges to build the graph index.
          </p>
          <div className="flex flex-col gap-3">
            <input 
              type="text" 
              placeholder="e.g., ../dummy_app"
              value={repoPath}
              onChange={(e) => setRepoPath(e.target.value)}
              className="w-full bg-black/40 border border-[var(--border-color)] rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-indigo-500 transition-colors"
            />
            <button 
              onClick={handleAnalyze}
              disabled={analyzing || !repoPath}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium py-3 rounded-lg transition-all shadow-[0_0_15px_rgba(99,102,241,0.2)]"
            >
              {analyzing ? 'Extracting AST...' : 'Build Graph Index'}
            </button>
          </div>

          <AnimatePresence>
            {analyzeResult && (
              <motion.div 
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                className="mt-4 p-4 bg-green-500/10 border border-green-500/20 rounded-lg overflow-hidden"
              >
                <div className="flex items-center gap-2 text-green-400 font-medium mb-2">
                  <Activity size={16} /> Graph Built Successfully
                </div>
                <div className="flex gap-4 text-sm text-[var(--text-secondary)]">
                  <div>Nodes: <span className="text-white font-mono">{analyzeResult.nodes_extracted}</span></div>
                  <div>Edges: <span className="text-white font-mono">{analyzeResult.edges_extracted}</span></div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-panel p-6 flex flex-col gap-4"
        >
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <Search size={20} className="text-purple-400" />
            2. Blast Radius Query
          </h2>
          <p className="text-sm text-[var(--text-secondary)] mb-2">
            Query the graph engine to find what breaks if a node is modified.
          </p>
          <div className="flex flex-col gap-3">
            <input 
              type="text" 
              placeholder="Enter Target Node ID..."
              value={nodeId}
              onChange={(e) => setNodeId(e.target.value)}
              className="w-full bg-black/40 border border-[var(--border-color)] rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-purple-500 transition-colors font-mono"
            />
            <button 
              onClick={handleBlastRadius}
              disabled={querying || !nodeId || !analyzeResult}
              className="bg-purple-600 hover:bg-purple-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium py-3 rounded-lg transition-all shadow-[0_0_15px_rgba(147,51,234,0.2)]"
            >
              {querying ? 'Traversing Graph...' : 'Calculate Blast Radius'}
            </button>
          </div>
        </motion.div>
      </div>

      <AnimatePresence>
        {impactData && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-panel p-6"
          >
            <h2 className="text-xl font-semibold flex items-center gap-2 mb-6">
              <AlertTriangle size={20} className="text-orange-400" />
              Impact Analysis: {impactData.impacted_nodes_count} Components Affected
            </h2>
            
            <div className="grid gap-3">
              {impactData.impacted_nodes.map((node: any, idx: number) => (
                <motion.div 
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.05 }}
                  key={node.id} 
                  className="p-4 bg-black/40 border border-[var(--border-color)] rounded-lg flex items-center justify-between hover:border-indigo-500/50 transition-colors group"
                >
                  <div className="flex items-center gap-4">
                    <div className="p-2 bg-white/5 rounded-md shadow-inner">
                      {getNodeIcon(node.type)}
                    </div>
                    <div>
                      <div className="font-mono text-sm font-medium text-white group-hover:text-indigo-300 transition-colors">
                        {node.name}
                      </div>
                      <div className="text-xs text-[var(--text-secondary)] mt-1">
                        {node.type} • {node.filepath}
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-2 text-xs font-medium px-3 py-1 bg-orange-500/10 text-orange-400 rounded-full border border-orange-500/20 shadow-[0_0_10px_rgba(249,115,22,0.1)]">
                    Depth {node.impact_depth}
                  </div>
                </motion.div>
              ))}
            </div>
            {impactData.impacted_nodes_count === 0 && (
              <div className="text-center py-8 text-[var(--text-secondary)]">
                No dependencies found. This component is safe to modify.
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export default App
