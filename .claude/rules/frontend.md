---
paths:
  - "agents/code_generator/**/*.py"
  - "agents/component_design/**/*.py"
  - "output/**/*"
  - "**/*.tsx"
  - "**/*.ts"
  - "**/*.jsx"
  - "**/*.js"
---

### 🛡️ Strict Linting Constraints (Phase D - The Sentinel)
All generated code is subject to **Sentinel Inspection**. The following will trigger an immediate auto-fix intervention:
1.  **No `any` Types**: Use `interface` or `type` definitions for all data.
2.  **No Unused Variables**: If it's not used, delete it.
3.  **No Console.log**: Production code must be silent.
4.  **No Broken Imports**: All paths must resolve or be aliased correctly.

### Frontend Code Generation Patterns

**Generated Project Structure:**
```
output/<project-name>/
├── src/
│   ├── App.tsx              # Main app component with router
│   ├── main.tsx             # Vite entry point
│   ├── pages/               # Route components
│   │   ├── Dashboard.tsx
│   │   ├── TaskDetail.tsx
│   │   └── Settings.tsx
│   ├── components/          # Reusable components
│   │   ├── TaskCard.tsx
│   │   ├── Header.tsx
│   │   └── Sidebar.tsx
│   └── types/               # TypeScript definitions
│       └── index.ts
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

**React Router v6 Pattern:**
```tsx
// App.tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import TaskDetail from './pages/TaskDetail';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/task/:id" element={<TaskDetail />} />
      </Routes>
    </BrowserRouter>
  );
}
```

**Component Patterns:**
Use functional components with TypeScript:
```tsx
interface TaskCardProps {
  title: string;
  status: 'pending' | 'complete';
  onToggle: (id: string) => void;
}

export function TaskCard({ title, status, onToggle }: TaskCardProps) {
  return (
    <div className="rounded-lg border p-4">
      <h3 className="text-lg font-semibold">{title}</h3>
      <span className={status === 'complete' ? 'text-green-600' : 'text-gray-500'}>
        {status}
      </span>
    </div>
  );
}
```

**Tailwind CSS Styling:**
- Use utility classes for all styling (avoid custom CSS)
- Responsive breakpoints: `sm:`, `md:`, `lg:`, `xl:`
- Common patterns:
  - Layout: `flex`, `grid`, `gap-4`, `p-4`, `m-2`
  - Typography: `text-lg`, `font-semibold`, `text-gray-700`
  - Colors: Use gray/blue/green scales (`bg-blue-500`, `text-gray-600`)

**ReactFlow Integration (for node-based UIs):**
```tsx
import ReactFlow, { Node, Edge, Controls, Background } from 'reactflow';
import 'reactflow/dist/style.css';

const nodes: Node[] = [
  { id: '1', position: { x: 0, y: 0 }, data: { label: 'Start' } },
];

const edges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2' },
];

export function FlowChart() {
  return (
    <div style={{ width: '100vw', height: '100vh' }}>
      <ReactFlow nodes={nodes} edges={edges}>
        <Controls />
        <Background />
      </ReactFlow>
    </div>
  );
}
```

**State Management:**
- Simple state: React `useState` and `useContext`
- Complex state: Zustand store
```tsx
import { create } from 'zustand';

interface TaskStore {
  tasks: Task[];
  addTask: (task: Task) => void;
}

export const useTaskStore = create<TaskStore>((set) => ({
  tasks: [],
  addTask: (task) => set((state) => ({ tasks: [...state.tasks, task] })),
}));
```

**Mock Data Generation:**
Include realistic mock data for tables/lists:
```tsx
const mockTasks = [
  { id: '1', title: 'Design homepage', status: 'pending' },
  { id: '2', title: 'Setup database', status: 'complete' },
];
```

**TypeScript Strict Mode:**
All generated code must pass TypeScript strict mode. Define types for all props, state, and API responses.

**Vite Configuration:**
Standard Vite + React + TypeScript template with Tailwind CSS plugin.
