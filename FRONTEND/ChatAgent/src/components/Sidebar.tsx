import { Bot, FileText, Settings, Database, Search, Plus } from "lucide-react"

export function Sidebar() {
  return (
    <div className="w-64 bg-slate-950 border-r border-slate-800 h-screen flex flex-col">
      {/* Logo */}
      <div className="px-6 py-6 border-b border-slate-800">
        <div className="text-xl font-bold text-white">🤖 AgentAPI</div>
        <div className="text-xs text-slate-400 mt-1">JSON-Driven Workflows</div>
      </div>

      {/* New Chat */}
      <div className="px-4 py-4">
        <button className="w-full flex items-center gap-2 px-3 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors">
          <Plus className="w-4 h-4" />
          <span className="text-sm font-medium">New Workflow</span>
        </button>
      </div>

      {/* Quick Actions */}
      <div className="px-4 py-2">
        <h3 className="text-xs font-semibold text-slate-400 uppercase mb-3">Quick Actions</h3>
        <div className="space-y-1">
          {[
            { label: "Create Enrollment", icon: "📋" },
            { label: "View States", icon: "🗺️" },
            { label: "Check Policies", icon: "📄" },
            { label: "Generate Report", icon: "📊" },
          ].map((action, i) => (
            <button
              key={i}
              className="w-full text-left text-xs text-slate-300 hover:text-white hover:bg-slate-900 px-3 py-2 rounded transition-colors flex items-center gap-2"
            >
              <span>{action.icon}</span>
              {action.label}
            </button>
          ))}
        </div>
      </div>

      {/* Navigation */}
      <nav className="px-4 py-4 space-y-2">
        {[
          { icon: Bot, label: "Chat Assistant" },
          { icon: FileText, label: "API Schemas" },
          { icon: Database, label: "Workflows" },
          { icon: Settings, label: "Settings" },
        ].map((item) => (
          <button
            key={item.label}
            className="w-full flex items-center gap-3 px-4 py-3 text-slate-300 hover:text-white hover:bg-slate-900 rounded-lg transition-colors"
          >
            <item.icon className="w-5 h-5" />
            <span className="text-sm">{item.label}</span>
          </button>
        ))}
      </nav>

      {/* Recent Workflows */}
      <div className="flex-1 px-4 py-4 overflow-y-auto">
        <div className="space-y-4">
          <div>
            <h3 className="text-xs font-semibold text-slate-400 uppercase mb-2">Recent Workflows</h3>
            <div className="space-y-1">
              {[
                "Create Full Enrollment - Delhi",
                "Policy Search - Maharashtra",
                "State Validation - Gujarat",
              ].map((workflow, i) => (
                <button
                  key={i}
                  className="w-full text-left text-xs text-slate-400 hover:text-slate-200 px-2 py-1.5 rounded hover:bg-slate-900 transition-colors truncate"
                >
                  {workflow}
                </button>
              ))}
            </div>
          </div>
          <div>
            <h3 className="text-xs font-semibold text-slate-400 uppercase mb-2">API Endpoints</h3>
            <div className="space-y-1">
              {[
                "/identifier/create",
                "/states",
                "/policies",
              ].map((endpoint, i) => (
                <button
                  key={i}
                  className="w-full text-left text-xs text-slate-400 hover:text-slate-200 px-2 py-1.5 rounded hover:bg-slate-900 transition-colors truncate font-mono"
                >
                  {endpoint}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* User Profile */}
      <div className="px-4 py-4 border-t border-slate-800">
        <button className="w-full flex items-center gap-3 px-3 py-3 bg-slate-900 rounded-lg hover:bg-slate-800 transition-colors">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white text-sm font-bold">
            AI
          </div>
          <div className="text-left flex-1">
            <p className="text-sm font-medium text-white">Agent Developer</p>
            <p className="text-xs text-slate-400">Pro Plan</p>
          </div>
        </button>
      </div>
    </div>
  )
}