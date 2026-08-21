import { motion } from "framer-motion"

function AssistantLogo({ size = 20, className = "" }) {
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

export default function AIAssistantButton() {
  const handleClick = () => {
    window.dispatchEvent(new Event("openAIAssistant"))
  }

  return (
    <motion.div
      className="fixed bottom-6 right-6 z-40"
      initial={{ scale: 0, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ delay: 0.8, type: "spring", stiffness: 260, damping: 20 }}
    >
      <motion.button
        onClick={handleClick}
        className="relative group flex items-center gap-3 px-4 py-3 bg-black text-white rounded-full border-2 border-black shadow-[4px_4px_0px_0px_rgba(0,0,0,1)] hover:bg-white hover:text-black transition-all font-sora cursor-pointer"
        whileHover={{ scale: 1.06, x: -2, y: -2 }}
        whileTap={{ scale: 0.94 }}
        aria-label="Open AI Assistant"
      >
        <span className="relative flex h-2.5 w-2.5">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
          <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500" />
        </span>
        
        <AssistantLogo size={18} className="group-hover:rotate-45 transition-transform duration-300" />
        
        <span className="text-xs sm:text-sm font-bold tracking-wide">Ask AI Jatin</span>
      </motion.button>
    </motion.div>
  )
}
