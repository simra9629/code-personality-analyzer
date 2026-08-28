from typing import Dict, Any, Optional

def get_signature(dist: Dict[str, int], f: Dict[str, Any]) -> Dict[str, str]:
    """Determines the composite signature phrase, checking for rare anomalies first."""
    primary = max(dist, key=dist.get) if dist else "Balanced Engineer"
    
    # --- RARE ANOMALIES (Overrides standard signatures) ---
    if primary == "Minimalist" and f.get('comment_count', 0) > 2:
        return {"name": "Overexplaining Minimalist", "text": "You write 5 lines of code and 15 lines explaining what those 5 lines do."}
    if primary == "Chaos Coder" and f.get('class_count', 0) > 0:
        return {"name": "Controlled Chaos", "text": "You understand Object-Oriented structure, but you actively choose violence anyway."}
    if primary == "Minimalist" and f.get("total_lines", 0) <= 3 and f.get("conditionals", 0) == 0:
        return {"name": "Code Golfer", "text": "Why use many line when few line do trick?"}
    if primary == "Overthinker" and f.get('print_count', 0) > 3:
        return {"name": "Anxious Debugger", "text": "Your code is 10% logic and 90% print statements making sure the logic worked."}

    # --- STANDARD VAULT ---
    vault = {
        "Chaos Coder": {"name": "Polished Chaos", "text": "It runs flawlessly, but God help whoever has to maintain it."},
        "Architect": {"name": "Cathedral Builder", "text": "You don't just solve problems, you build highly-scalable monuments to them."},
        "Speedster": {"name": "The One-Liner", "text": "Readability is a myth. Execution speed is all that matters."},
        "Minimalist": {"name": "The Essentialist", "text": "You strip away everything that isn't absolutely necessary to compile."},
        "Balanced Engineer": {"name": "The Anchor", "text": "No drama. No over-engineering. It just does exactly what it needs to do."},
        "Tinkerer": {"name": "Curious Tinkerer", "text": "This feels less like a strict plan and more like a wild exploration."},
        "Overengineer": {"name": "The Abstractor", "text": "You built a factory to produce a factory that prints 'Hello World'."},
        "Overthinker": {"name": "Defensive Driver", "text": "You code as if the compiler is actively trying to assassinate you."},
        "Storyteller": {"name": "The Novelist", "text": "You treat your source code like an ongoing fantasy series."},
        "Pythonic Wizard": {"name": "The Alchemist", "text": "You use language-specific magic to turn complex logic into elegant incantations."},
        "Pragmatist": {"name": "The Realist", "text": "You aren't here to write poetry. You are here to close the Jira ticket."},
        "Control Freak": {"name": "The Puppet Master", "text": "Every branch, every state, every outcome — you've accounted for all of it. Nothing happens without your permission."},
        "Perfectionist": {"name": "The Precision Master", "text": "You don't trust loose ends. Every line is explained, structured, and accounted for."},
        "Apprentice": {"name": "The Learning Mind", "text": "Short, simple, and honest. You're still figuring things out, and every line shows it."},
        "Monolith Coder": {"name": "The Monolith Builder", "text": "One block, start to finish. Functions are a suggestion you haven't taken yet."},
        "Console Cowboy": {"name": "The Console Cowboy", "text": "No debugger, no breakpoints — just print statements and gut instinct."},
        "Bunker Builder": {"name": "The Bunker Builder", "text": "Structured AND defensive. You architect it well, then armor it against everything that could go wrong."},
        "Kitchen Sink Engineer": {"name": "The Kitchen Sink Engineer", "text": "Loops, branches, classes, error handling — it's all in here, all in one file."},
        "The Improviser": {"name": "The Improviser", "text": "No functions, no classes, just globals and momentum. It works, somehow."}
    }
    
    return vault.get(primary, {"name": "The Enigma", "text": "Your code defies standard classification."})


def map_profile(dist: Dict[str, int], traits: list, features: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Packages the distribution and traits into the JSON format for the UI."""
    if not dist:
        dist = {"Balanced Engineer": 100}
        
    sorted_dist = sorted(dist.items(), key=lambda x: x[1], reverse=True)
    primary_key = sorted_dist[0][0]
    primary_pct = sorted_dist[0][1]
    
    sec_key = sorted_dist[1][0] if len(sorted_dist) > 1 else None
    sec_pct = sorted_dist[1][1] if len(sorted_dist) > 1 else 0

    # --- THE DUAL-CORE OVERRIDE ---
    # If the top two traits are fighting for dominance (<10% spread)
    signature = get_signature(dist, features)
    if sec_key and (primary_pct - sec_pct) <= 12:
        signature = {
            "name": f"Dual-Core: {primary_key.split()[0]} & {sec_key.split()[0]}",
            "text": f"A rare equilibrium. You constantly tear yourself between {primary_key} instincts and {sec_key} habits."
        }

    # --- DYNAMIC SUMMARY TONE ---
    if primary_pct > 65:
        tone = "Dominant Trait Detected: "
    elif primary_pct > 50:
        tone = "Strong Leaning: "
    else:
        tone = "Complex Profile: "

    summaries = {
        "Chaos Coder": "Your code suggests a high level of technical intelligence paired with a distinct disregard for convention. You build fast and break things.",
        "Speedster": "You prioritize execution and brevity over readability, treating codebase navigation like a sprint rather than a marathon.",
        "Minimalist": "You strip away everything that isn't absolutely necessary, leaving only the bare algorithmic bones.",
        "Architect": "You show a deep respect for structural integrity, occasionally prioritizing theoretical purity over just shipping the feature.",
        "Overthinker": "Your defensive programming habits suggest you've been hurt by production bugs in the past. You trust no one, not even your own inputs.",
        "Pragmatist": "You write straightforward, functional code without getting bogged down in philosophical debates about 'clean architecture'.",
        "Pythonic Wizard": "You leverage advanced, language-specific features to compress complex logic into highly elegant, albeit sometimes cryptic, structures.",
        "Storyteller": "You view code as a medium for communication, often going out of your way to explain the 'why' as much as the 'how'.",
        "Tinkerer": "Your code reads like a stream of consciousness, optimizing for exploration and rapid prototyping rather than rigid, long-term structure.",
        "Overengineer": "You have a tendency to build robust, highly scalable, polymorphic factories to solve relatively simple problems.",
        "Balanced Engineer": "You possess the rare ability to write code that simply does what it needs to do, avoiding both chaotic shortcuts and over-engineered traps.",
        "Control Freak": "You don't trust the system, so you control every possible outcome, branching for every state before it can surprise you.",
        "Perfectionist": "You don't trust loose ends. Everything is explained, structured, and accounted for before you consider it done.",
        "Apprentice": "You're still building your instincts, favoring short, direct code over anything clever or elaborate.",
        "Monolith Coder": "You write in one continuous block rather than breaking logic into smaller, reusable pieces.",
        "Console Cowboy": "You debug by scattering print statements through the code rather than reaching for a real debugger.",
        "Bunker Builder": "You combine real structure with heavy defensive programming — organized, and armored against failure.",
        "Kitchen Sink Engineer": "You reach for every tool available — loops, branches, classes, error handling — often all in the same file.",
        "The Improviser": "You work directly with global state and momentum rather than organizing into functions or classes."
    }

    # --- ASSEMBLE PAYLOAD ---
    profile = {
        "primary_key": primary_key,
        "primary_formatted": f"{primary_key} — {primary_pct}%",
        "composite_signature": signature, 
        "base_traits": traits[:4],  # Cap at top 4 traits so the UI doesn't overflow
        "summary": f"{tone}{summaries.get(primary_key, 'Your code is highly functional.')}"
    }
    
    # Only show secondary trait if it actually registers above background noise
    if sec_pct > 10:
        profile["secondary_formatted"] = f"{sec_key} — {sec_pct}%"
    else:
        profile["secondary_formatted"] = None
            
    return profile