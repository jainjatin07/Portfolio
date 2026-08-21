import { useState, useEffect, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { 
  TbMicrophone, 
  TbMicrophoneOff, 
  TbSend, 
  TbVolume, 
  TbVolumeOff, 
  TbCopy, 
  TbCheck, 
  TbTrash, 
  TbX, 
  TbSparkles,
  TbExternalLink,
  TbArrowUpRight
} from "react-icons/tb"

// Professional Minimalist AI Assistant Emblem Logo Component
function AssistantLogo({ size = 24, className = "" }) {
  return (
    <svg 
      width={size} 
      height={size} 
      viewBox="0 0 24 24" 
      fill="none" 
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      <path 
        d="M12 2C12 7.52285 7.52285 12 2 12C7.52285 12 12 16.4771 12 22C12 16.4771 16.4771 12 22 12C16.4771 12 12 7.52285 12 2Z" 
        fill="currentColor"
      />
      <circle cx="12" cy="12" r="2.5" fill="white" />
    </svg>
  )
}

// Production quick prompt chips
const QUICK_PROMPTS = [
  "📄 Summarize Jatin's full resume & background",
  "🛠️ What are Jatin's core AI/LLM & RAG skills?",
  "📜 Show Jatin's certifications with verification links",
  "🎓 Show Jatin's academic record & marks",
  "💼 Tell me about Jatin's Provisioning Tech internship",
  "📬 How can I contact or connect with Jatin?",
]

// Knowledge base for instant client-side RAG fallback
const RESUME_KNOWLEDGE = [
  {
    keywords: ["who", "jatin", "about", "bio", "background", "summary", "profile", "resume"],
    content: "Jatin Jain is an AI Engineer specializing in LLM applications, Retrieval-Augmented Generation (RAG) systems, and conversational AI solutions. Skilled in Python, Machine Learning, NLP, LangChain, PyTorch, and Vector Databases (FAISS, ChromaDB). Currently completing a B.Tech degree with strong hands-on experience in building AI workflows."
  },
  {
    keywords: ["skill", "tech", "stack", "python", "langchain", "pytorch", "model", "tools", "faiss", "groq", "whisper"],
    content: "Jatin's technical skill set includes:\n• AI & GenAI: RAG Architecture, LangChain, LangGraph, LLMs (Groq, OpenAI, Llama 3.3), Hugging Face Embeddings, Faster Whisper Speech Recognition.\n• Vector Databases: FAISS, ChromaDB.\n• Frameworks & Languages: Python, PyTorch, TensorFlow, FastAPI, React, Node.js, TailwindCSS.\n• Tools: Git, Docker, Linux, VS Code, Google Colab."
  },
  {
    keywords: ["project", "rag", "langgraph", "portfolio", "chess", "speech", "whisper", "bot", "assistant"],
    content: "Selected Projects by Jatin Jain:\n1. Personal AI Assistant with LangGraph & RAG: Built a conversational agent with document loading (PyMuPDFLoader), FAISS vector store persistence, dynamic query classification (Personal vs General), and Whisper voice-to-text integration.\n2. Interactive 3D Chess AI: Playable Chess AI embedded into portfolio using React-Three-Fiber and custom tactical evaluation algorithms.\n3. LLM Document Intelligence Pipeline: Efficient PDF document chunking and vector retrieval with HuggingFace MiniLM embeddings."
  },
  {
    keywords: ["contact", "email", "linkedin", "github", "hire", "reach", "location", "social", "phone", "whatsapp"],
    content: "You can get in touch with Jatin Jain via:\n• Email: jainjatin386@gmail.com\n• LinkedIn: https://www.linkedin.com/in/jainjatin07/\n• GitHub: https://github.com/jainjatin07\n• Phone/WhatsApp: +91 7466804158 (WhatsApp: https://wa.me/917466804158)"
  },
  {
    keywords: ["education", "college", "degree", "university", "btech", "study"],
    content: "Jatin Jain is pursuing his B.Tech with a focused specialization in Computer Science & Artificial Intelligence, demonstrating strong academic and practical project execution in Generative AI."
  }
]

// Inline formatting helper (Bold text & clickable URLs / Markdown links)
function FormatInline({ text }) {
  if (!text) return null

  const processBold = (str, keyPrefix) => {
    const parts = str.split(/(\*\*[^*]+\*\*)/g)
    return parts.map((part, i) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return (
          <strong key={`${keyPrefix}-b-${i}`} className="font-semibold text-black">
            {part.slice(2, -2)}
          </strong>
        )
      }
      return part
    })
  }

  // Matches [Label](URL) OR plain URLs
  const linkRegex = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)|(https?:\/\/[^\s)]+)/g
  const elements = []
  let lastIdx = 0
  let match
  let count = 0

  while ((match = linkRegex.exec(text)) !== null) {
    if (match.index > lastIdx) {
      elements.push(processBold(text.slice(lastIdx, match.index), `txt-${count}`))
    }

    if (match[1] && match[2]) {
      const label = match[1]
      const url = match[2]
      elements.push(
        <motion.a
          key={`md-link-${count}`}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          whileHover={{ scale: 1.03, x: -1, y: -1 }}
          whileTap={{ scale: 0.97 }}
          className="inline-flex items-center gap-1.5 px-3 py-1 my-1 rounded-lg bg-black text-white hover:bg-white hover:text-black border-2 border-black text-xs font-semibold transition-all shadow-[2.5px_2.5px_0px_0px_rgba(0,0,0,1)] cursor-pointer group shrink-0"
        >
          <span>{label}</span>
          <TbExternalLink size={13} className="text-white group-hover:text-black transition-colors shrink-0" />
        </motion.a>
      )
    } else if (match[3]) {
      const url = match[3]
      elements.push(
        <motion.a
          key={`raw-link-${count}`}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          whileHover={{ scale: 1.03, x: -1, y: -1 }}
          whileTap={{ scale: 0.97 }}
          className="inline-flex items-center gap-1.5 px-3 py-1 my-1 rounded-lg bg-black text-white hover:bg-white hover:text-black border-2 border-black text-xs font-semibold transition-all shadow-[2.5px_2.5px_0px_0px_rgba(0,0,0,1)] cursor-pointer group shrink-0"
        >
          <span className="truncate max-w-[200px] sm:max-w-[280px]">View Link</span>
          <TbArrowUpRight size={13} className="text-white group-hover:text-black transition-colors shrink-0" />
        </motion.a>
      )
    }

    lastIdx = match.index + match[0].length
    count++
  }

  if (lastIdx < text.length) {
    elements.push(processBold(text.slice(lastIdx), `txt-end`))
  }

  return <>{elements}</>
}

// Full Markdown renderer component for assistant messages
function FormattedMessage({ content }) {
  if (!content) return null

  const lines = content.split("\n")
  return (
    <div className="space-y-2 text-xs sm:text-sm leading-relaxed font-normal text-black">
      {lines.map((line, idx) => {
        const trimmed = line.trim()
        if (!trimmed) return <div key={idx} className="h-1" />

        // Heading 1 (# Title)
        if (trimmed.startsWith("# ")) {
          return (
            <h1 key={idx} className="text-base sm:text-lg font-extrabold text-black mt-3 mb-1.5 pb-1 border-b-2 border-black flex items-center gap-2">
              <FormatInline text={trimmed.slice(2)} />
            </h1>
          )
        }

        // Heading 2 (## Section Title)
        if (trimmed.startsWith("## ")) {
          return (
            <h2 key={idx} className="text-sm sm:text-base font-bold text-black mt-3 mb-1 pb-0.5 border-b-2 border-black/80 flex items-center gap-2">
              <FormatInline text={trimmed.slice(3)} />
            </h2>
          )
        }

        // Heading 3 (### Sub-Category)
        if (trimmed.startsWith("### ")) {
          return (
            <h3 key={idx} className="text-xs sm:text-sm font-bold uppercase tracking-wider text-zinc-900 mt-3 mb-1 flex items-center gap-1.5">
              <FormatInline text={trimmed.slice(4)} />
            </h3>
          )
        }

        // Bullet list item (- Item or * Item)
        if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
          return (
            <div key={idx} className="flex items-start gap-2 ml-1 my-1">
              <span className="w-1.5 h-1.5 rounded-full bg-black mt-2 shrink-0 opacity-80" />
              <div className="flex-1">
                <FormatInline text={trimmed.slice(2)} />
              </div>
            </div>
          )
        }

        // Numbered list item (1. Item)
        const numMatch = trimmed.match(/^(\d+)\.\s+(.*)/)
        if (numMatch) {
          return (
            <div key={idx} className="flex items-start gap-2.5 ml-0.5 my-1.5">
              <span className="w-5 h-5 rounded-md bg-black text-white text-[11px] font-bold flex items-center justify-center border-2 border-black shrink-0 mt-0.5 font-mono shadow-[1.5px_1.5px_0px_0px_rgba(0,0,0,1)]">
                {numMatch[1]}
              </span>
              <div className="flex-1 pt-0.5">
                <FormatInline text={numMatch[2]} />
              </div>
            </div>
          )
        }

        // Default paragraph
        return (
          <p key={idx} className="my-1 text-black">
            <FormatInline text={trimmed} />
          </p>
        )
      })}
    </div>
  )
}

export default function AIAssistantModal({ isOpen, onClose }) {
  const [messages, setMessages] = useState([])
  const [inputValue, setInputValue] = useState("")
  const [isThinking, setIsThinking] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [copiedId, setCopiedId] = useState(null)
  const [activeSpeechId, setActiveSpeechId] = useState(null)

  const chatContainerRef = useRef(null)
  const recognitionRef = useRef(null)

  // Auto scroll to bottom of chat
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight
    }
  }, [messages, isThinking])

  // Initialize Speech Recognition if browser supports it
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition()
      recognition.continuous = false
      recognition.interimResults = false
      recognition.lang = "en-US"

      recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript
        setInputValue(transcript)
        setIsListening(false)
        handleSendMessage(transcript)
      }

      recognition.onerror = () => {
        setIsListening(false)
      }

      recognition.onend = () => {
        setIsListening(false)
      }

      recognitionRef.current = recognition
    }
  }, [])

  // Toggle Voice Recording
  const toggleListening = () => {
    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. You can type your query instead!")
      return
    }

    if (isListening) {
      recognitionRef.current.stop()
      setIsListening(false)
    } else {
      try {
        recognitionRef.current.start()
        setIsListening(true)
      } catch (err) {
        console.error(err)
      }
    }
  }

  // Text-To-Speech Output
  const speakMessage = (id, text) => {
    if (!("speechSynthesis" in window)) return

    if (activeSpeechId === id) {
      window.speechSynthesis.cancel()
      setActiveSpeechId(null)
      return
    }

    window.speechSynthesis.cancel()
    const cleanText = text.replace(/[*_#•\[\]()]/g, "")
    const utterance = new SpeechSynthesisUtterance(cleanText)
    utterance.rate = 1.0

    utterance.onend = () => setActiveSpeechId(null)
    utterance.onerror = () => setActiveSpeechId(null)

    setActiveSpeechId(id)
    window.speechSynthesis.speak(utterance)
  }

  // Copy message to clipboard
  const handleCopy = (id, text) => {
    navigator.clipboard.writeText(text)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 2000)
  }

  // Local RAG Classifier & Knowledge Retrieval Engine Fallback
  const processQueryLocal = (queryText) => {
    // Strip leading emojis and whitespace
    const cleanText = queryText.replace(/^[^\w\s]+/, "").trim()
    const qLower = cleanText.toLowerCase()
    
    // Classify: Personal vs General
    const personalKeywords = ["jatin", "resume", "skill", "project", "contact", "email", "phone", "whatsapp", "experience", "education", "who", "background", "hire", "rag", "portfolio"]
    const isPersonal = personalKeywords.some(kw => qLower.includes(kw))
    
    if (isPersonal) {
      let bestMatch = null
      let maxScore = 0

      RESUME_KNOWLEDGE.forEach(item => {
        let score = 0
        item.keywords.forEach(kw => {
          if (qLower.includes(kw)) {
            // Specific intent keywords get higher weight than generic "jatin"/"resume"
            score += (kw === "jatin" || kw === "resume") ? 1 : 3
          }
        })
        if (score > maxScore) {
          maxScore = score
          bestMatch = item
        }
      })

      if (bestMatch && maxScore > 0) {
        return {
          queryType: "PERSONAL",
          content: bestMatch.content
        }
      }

      return {
        queryType: "PERSONAL",
        content: "I searched Jatin's resume and documents. Jatin Jain is an AI Engineer specializing in LLMs, RAG systems (LangChain, LangGraph, FAISS), Python, and PyTorch. For specific inquiries, feel free to contact him at jainjatin386@gmail.com!"
      }
    } else {
      return {
        queryType: "GENERAL",
        content: `I am answering based on general AI knowledge: "${queryText}". If you want specific details about Jatin Jain's portfolio, background, or RAG projects, try asking about his resume, skills, or contact info!`
      }
    }
  }

  // Background wake-up ping for Render cold start
  useEffect(() => {
    if (isOpen) {
      const backendUrl = import.meta.env.VITE_BACKEND_URL || "https://portfolio-ftol.onrender.com"
      fetch(backendUrl).catch(() => null)
    }
  }, [isOpen])

  // Handle Send Message
  const handleSendMessage = async (textToSend) => {
    const query = textToSend || inputValue
    if (!query.trim() || isThinking) return

    const userMsgId = `user-${Date.now()}`
    const userMessage = {
      id: userMsgId,
      sender: "user",
      content: query,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
    }

    setMessages(prev => [...prev, userMessage])
    setInputValue("")
    setIsThinking(true)

    try {
      // Attempt backend API call with cold-start retries
      const backendUrl = import.meta.env.VITE_BACKEND_URL || "https://portfolio-ftol.onrender.com"
      let res = null
      
      for (let attempt = 0; attempt < 3; attempt++) {
        try {
          const controller = new AbortController()
          const timeoutId = setTimeout(() => controller.abort(), 20000)
          res = await fetch(`${backendUrl}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: query }),
            signal: controller.signal
          })
          clearTimeout(timeoutId)
          if (res && res.ok) break
        } catch {
          if (attempt < 2) await new Promise(r => setTimeout(r, 1500))
        }
      }

      let assistantResponse = null
      if (res && res.ok) {
        const data = await res.json()
        assistantResponse = {
          queryType: data.query_type || "PERSONAL",
          content: data.reply || data.response
        }
      } else {
        // Fallback to local intelligent RAG engine
        await new Promise(r => setTimeout(r, 600))
        assistantResponse = processQueryLocal(query)
      }

      const botMessage = {
        id: `bot-${Date.now()}`,
        sender: "assistant",
        queryType: assistantResponse.queryType,
        content: assistantResponse.content,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
      }

      setMessages(prev => [...prev, botMessage])
    } catch {
      const fallback = processQueryLocal(query)
      setMessages(prev => [...prev, {
        id: `bot-${Date.now()}`,
        sender: "assistant",
        queryType: fallback.queryType,
        content: fallback.content,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
      }])
    } finally {
      setIsThinking(false)
    }
  }

  // Clear chat log
  const clearChat = () => {
    if (window.speechSynthesis) window.speechSynthesis.cancel()
    setActiveSpeechId(null)
    setMessages([])
  }

  if (!isOpen) return null

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-5 bg-black/75 backdrop-blur-xl overflow-hidden font-sora"
        onClick={onClose}
      >
        <motion.div
          initial={{ scale: 0.88, opacity: 0, y: 30 }}
          animate={{ scale: 1, opacity: 1, y: 0 }}
          exit={{ scale: 0.88, opacity: 0, y: 20 }}
          transition={{ type: "spring", damping: 28, stiffness: 350 }}
          className="relative w-full max-w-3xl h-[88vh] max-h-[780px] bg-white text-black rounded-3xl border-3 border-black shadow-[12px_12px_0px_0px_rgba(0,0,0,1)] overflow-hidden flex flex-col"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header (Modern Minimalist ChatGPT Style) */}
          <div className="flex items-center justify-between px-5 py-4 border-b-3 border-black bg-white shrink-0">
            <div className="flex items-center gap-3">
              <motion.div 
                initial={{ rotate: -90, scale: 0 }}
                animate={{ rotate: 0, scale: 1 }}
                transition={{ type: "spring", stiffness: 300, damping: 20 }}
                className="w-10 h-10 rounded-2xl bg-black text-white flex items-center justify-center border-2 border-black shadow-[3px_3px_0px_0px_rgba(0,0,0,1)]"
              >
                <AssistantLogo size={22} className="text-white animate-spin-slow" />
              </motion.div>
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-base sm:text-lg font-black text-black leading-none tracking-tight">
                    JATIN AI
                  </h2>
                  <span className="flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-black text-white border border-black shadow-[1px_1px_0px_0px_rgba(0,0,0,1)] font-mono">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
                    ONLINE
                  </span>
                </div>
                <p className="text-[11px] font-semibold text-zinc-500 mt-0.5">
                  Production Intelligence Assistant
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              {messages.length > 0 && (
                <motion.button
                  whileHover={{ scale: 1.08, x: -1, y: -1 }}
                  whileTap={{ scale: 0.92 }}
                  onClick={clearChat}
                  className="p-2 rounded-xl text-black hover:bg-black hover:text-white border-2 border-black transition-all shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] cursor-pointer"
                  title="Clear Chat"
                >
                  <TbTrash size={18} />
                </motion.button>
              )}
              <motion.button
                whileHover={{ scale: 1.08, x: -1, y: -1 }}
                whileTap={{ scale: 0.92 }}
                onClick={onClose}
                className="p-2 rounded-xl text-black hover:bg-black hover:text-white border-2 border-black transition-all shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] cursor-pointer"
                title="Close Assistant"
              >
                <TbX size={20} />
              </motion.button>
            </div>
          </div>

          {/* Chat Container */}
          <div
            ref={chatContainerRef}
            className="flex-1 p-4 sm:p-6 overflow-y-auto space-y-6 bg-[#fcfcfc] scrollbar-thin scrollbar-thumb-black"
          >
            {/* Opening Welcome Screen (ChatGPT Modern Aesthetic) */}
            {messages.length === 0 && (
              <motion.div
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.35 }}
                className="h-full min-h-[380px] flex flex-col items-center justify-center text-center p-4"
              >
                {/* Professional Logo Emblem Opening Animation */}
                <motion.div 
                  initial={{ scale: 0, rotate: -180 }}
                  animate={{ scale: 1, rotate: 0 }}
                  transition={{ type: "spring", stiffness: 200, damping: 18 }}
                  whileHover={{ rotate: 180, scale: 1.08 }}
                  className="relative w-18 h-18 rounded-3xl bg-black text-white border-3 border-black shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] flex items-center justify-center mb-6 cursor-pointer group"
                >
                  <AssistantLogo size={36} className="text-white" />
                  <div className="absolute -inset-1 rounded-3xl border border-black/20 animate-pulse pointer-events-none" />
                </motion.div>

                <motion.h2 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 }}
                  className="text-2xl sm:text-3xl font-black text-black tracking-tight max-w-md"
                >
                  How can I help you today regarding <span className="underline decoration-wavy decoration-black underline-offset-6">Jatin?</span>
                </motion.h2>

                <motion.p 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.15 }}
                  className="text-xs sm:text-sm text-zinc-600 mt-2 max-w-md font-medium"
                >
                  Ask anything about Jatin Jain's AI engineering background, RAG projects, academic record, verified certificate links, or contact info.
                </motion.p>

                {/* Staggered Quick Prompts */}
                <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-xl w-full">
                  {QUICK_PROMPTS.map((promptText, idx) => (
                    <motion.button
                      key={idx}
                      initial={{ opacity: 0, y: 12 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: idx * 0.05 + 0.2 }}
                      onClick={() => handleSendMessage(promptText)}
                      disabled={isThinking}
                      whileHover={{ scale: 1.02, x: -2, y: -2 }}
                      whileTap={{ scale: 0.98 }}
                      className="p-3.5 text-left rounded-2xl bg-white text-black border-2 border-black text-xs font-bold shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:bg-black hover:text-white transition-all flex items-center justify-between group cursor-pointer"
                    >
                      <span className="leading-snug pr-2">{promptText}</span>
                      <TbSparkles size={16} className="text-black group-hover:text-white transition-colors shrink-0" />
                    </motion.button>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Chat Messages */}
            {messages.map((msg) => {
              const isUser = msg.sender === "user"

              return (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, y: 12, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  transition={{ duration: 0.25, ease: "easeOut" }}
                  className={`flex flex-col ${isUser ? "items-end" : "items-start"}`}
                >
                  <div
                    className={`max-w-[90%] sm:max-w-[82%] rounded-2xl p-4 sm:p-5 border-2 border-black ${
                      isUser
                        ? "bg-black text-white rounded-tr-none shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]"
                        : "bg-white text-black rounded-tl-none shadow-[5px_5px_0px_0px_rgba(0,0,0,1)]"
                    }`}
                  >
                    {/* Message Content */}
                    <div className="text-xs sm:text-sm leading-relaxed font-medium">
                      {isUser ? (
                        <div className="whitespace-pre-wrap text-white font-semibold">{msg.content}</div>
                      ) : (
                        <FormattedMessage content={msg.content} />
                      )}
                    </div>

                    {/* Footer Actions for Assistant */}
                    {!isUser && (
                      <div className="flex items-center justify-between mt-4 pt-2.5 border-t-2 border-black/10 text-black">
                        <span className="text-[10px] font-mono font-bold uppercase text-zinc-400 tracking-wider flex items-center gap-1">
                          <AssistantLogo size={12} className="text-black" />
                          Grounded RAG Response
                        </span>

                        <div className="flex items-center gap-2">
                          <motion.button
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.9 }}
                            onClick={() => speakMessage(msg.id, msg.content)}
                            className={`p-1.5 rounded-lg border border-black hover:bg-black hover:text-white transition-colors ${
                              activeSpeechId === msg.id ? "bg-black text-white animate-pulse" : "bg-white"
                            }`}
                            title="Read out loud"
                          >
                            {activeSpeechId === msg.id ? <TbVolume size={15} /> : <TbVolumeOff size={15} />}
                          </motion.button>
                          <motion.button
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.9 }}
                            onClick={() => handleCopy(msg.id, msg.content)}
                            className="p-1.5 rounded-lg border border-black bg-white hover:bg-black hover:text-white transition-colors flex items-center gap-1"
                            title="Copy message"
                          >
                            {copiedId === msg.id ? (
                              <>
                                <TbCheck size={15} className="text-emerald-500" />
                                <span className="text-[10px] font-bold text-emerald-600">Copied!</span>
                              </>
                            ) : (
                              <TbCopy size={15} />
                            )}
                          </motion.button>
                        </div>
                      </div>
                    )}
                  </div>

                  {isUser && (
                    <span className="text-[10px] text-zinc-500 mt-1 px-1 font-mono font-semibold">{msg.timestamp}</span>
                  )}
                </motion.div>
              )
            })}

            {/* Sketchy Loading Indicator */}
            {isThinking && (
              <motion.div
                initial={{ opacity: 0, y: 8, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 8, scale: 0.95 }}
                className="flex items-center gap-3 p-4 rounded-2xl bg-white border-2 border-black max-w-xs shadow-[4px_4px_0px_0px_rgba(0,0,0,1)]"
              >
                <div className="w-8 h-8 rounded-xl bg-black text-white flex items-center justify-center shrink-0 border border-black shadow-[1.5px_1.5px_0px_0px_rgba(0,0,0,1)]">
                  <AssistantLogo size={18} className="animate-spin text-white" />
                </div>
                <div className="flex flex-col">
                  <span className="text-xs font-black text-black tracking-wide">Jatin AI Generating...</span>
                  <span className="text-[10px] font-mono text-zinc-500">Processing FAISS Context</span>
                </div>
              </motion.div>
            )}
          </div>

          {/* Floating ChatGPT Style Prompt Bar */}
          <div className="p-4 sm:p-5 bg-white border-t-3 border-black shrink-0">
            <form
              onSubmit={(e) => {
                e.preventDefault()
                handleSendMessage()
              }}
              className="relative max-w-2xl mx-auto flex items-center gap-2 bg-white border-2 border-black rounded-full p-2 pl-5 shadow-[6px_6px_0px_0px_rgba(0,0,0,1)] focus-within:shadow-[8px_8px_0px_0px_rgba(0,0,0,1)] focus-within:-translate-y-0.5 transition-all"
            >
              {/* Text Input */}
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder={isListening ? "Listening to your voice..." : "Ask Jatin's AI anything..."}
                disabled={isThinking}
                className="flex-1 bg-transparent text-xs sm:text-sm text-black placeholder-zinc-400 font-semibold focus:outline-none"
              />

              {/* Voice Button */}
              <motion.button
                type="button"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={toggleListening}
                className={`p-2.5 rounded-full border-2 border-black transition-all shrink-0 cursor-pointer ${
                  isListening
                    ? "bg-red-500 text-white animate-pulse shadow-[2px_2px_0px_0px_rgba(0,0,0,1)]"
                    : "bg-white text-black hover:bg-black hover:text-white shadow-[2px_2px_0px_0px_rgba(0,0,0,1)]"
                }`}
                title={isListening ? "Listening... Click to stop" : "Voice Input"}
              >
                {isListening ? <TbMicrophoneOff size={18} /> : <TbMicrophone size={18} />}
              </motion.button>

              {/* Send Button */}
              <motion.button
                type="submit"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                disabled={!inputValue.trim() || isThinking}
                className="p-2.5 bg-black text-white rounded-full border-2 border-black disabled:opacity-30 disabled:cursor-not-allowed hover:bg-white hover:text-black transition-all shrink-0 shadow-[2px_2px_0px_0px_rgba(0,0,0,1)] cursor-pointer"
              >
                <TbSend size={18} />
              </motion.button>
            </form>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  )
}
