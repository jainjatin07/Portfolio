import SEOHead from "../components/SEOHead"
import Projects from "../components/Projects"

export default function ProjectsPage() {
  return (
    <div className="mt-24">
      <SEOHead
        title="Projects by Jatin Jain | Ather RAG, Aurelia Multi-Agent System & AI Assistants"
        description="Explore AI engineering projects by Jatin Jain — Ather Conversational Hybrid RAG Assistant, Aurelia Multi-Agent Research System, NemiVerse Voice Assistant, Junovision Facial Recognition Attendance System."
        keywords="Jatin Jain projects, Ather RAG Assistant, Aurelia Multi-Agent System, NemiVerse Virtual Assistant, Junovision Attendance System, LangGraph Projects, Python AI Projects"
        canonicalPath="/projects"
      />
      <Projects />
    </div>
  )
}
