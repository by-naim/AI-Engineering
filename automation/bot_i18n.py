"""Controller-specific Bangla labels and safe errors."""

MODE_BN = {"quick": "দ্রুত রিভিশন", "standard": "সাধারণ শেখা", "deep": "গভীর অনুশীলন"}
LABELS_BN = {"demand": "চাইলে দেখব", "gentle": "হালকা রিমাইন্ডার", "scheduled": "নির্ধারিত সময়"}
PAIRS_BN = {"mode": "মোড", "paused": "রিমাইন্ডার থামানো", "total": "মোট টপিক", "completed": "শেষ হয়েছে"}

_ERRORS = {
    "Use /goto TOPIC_ID with a valid topic ID.": "/goto TOPIC_ID দিয়ে সঠিক টপিক আইডি লিখো। /topics বা /search দিয়ে খুঁজে নাও।",
    "This topic is already completed. Use /goto or /back to switch topics.": "টপিকটি আগেই সম্পন্ন। বদলাতে /goto বা /back লিখো।",
    "Use /heatmap log TOPIC with a valid topic ID.": "/heatmap log TOPIC দিয়ে সঠিক টপিক আইডি লিখো।",
    "Choose a topic with /heatmap log TOPIC.": "/heatmap log TOPIC দিয়ে টপিক বেছে নাও।",
    "Practice URL must link to a GitHub commit.": "অনুশীলনের লিংকটি একটি GitHub commit-এর হতে হবে।",
    "Choose a positive number of sessions, or leave the intention unset.": "সেশনের জন্য শূন্যের চেয়ে বড় সংখ্যা দাও, না হলে /settings intention off লিখো।",
    "No current topic to set aside.": "পরে রাখার মতো কোনো বর্তমান টপিক নেই।",
    "Choose an incomplete topic from the curriculum.": "কারিকুলাম থেকে এখনো শেষ হয়নি এমন একটি টপিক বেছে নাও।",
    "Choose a topic you set aside.": "/return list থেকে পরে রাখা কোনো টপিক বেছে নাও।",
    "Resume a topic you set aside before recording progress.": "অগ্রগতি সেভ করার আগে /return দিয়ে একটি টপিক আবার শুরু করো।",
    "All lessons are complete.": "সব লেসন শেষ।",
    "Answer each objective question exactly once.": "প্রতিটি বিকল্পভিত্তিক প্রশ্নের উত্তর একবার করে দাও।",
    "Select a valid answer for each objective question.": "প্রতিটি বিকল্পভিত্তিক প্রশ্নে সঠিক ফরম্যাটে একটি অপশন দাও।",
    "No objective answer key. Confirm your own assessment instead.": "স্বয়ংক্রিয়ভাবে মেলানোর উত্তর নেই। নিজের কাজ নিজে যাচাই করো।",
    "Objective assessment requires at least 80% correct. Try again.": "বিকল্পভিত্তিক কুইজে অন্তত ৮০% উত্তর সঠিক হতে হবে। আবার চেষ্টা করো।",
    "Confirm both practice and assessment before completing the lesson.": "লেসন শেষ করতে আগে /practiced ও /assessed yes দিয়ে অনুশীলন ও যাচাই নিশ্চিত করো।",
    "Choose between 1 and 365 days.": "১ থেকে ৩৬৫ দিনের মধ্যে একটি সংখ্যা দাও।",
    "This topic has no planned review.": "এই টপিকের কোনো নির্ধারিত রিভিশন নেই।",
    "A review is not available for this topic yet.": "এই টপিকের রিভিশন এখনো করা যাবে না।",
    "On Demand mode does not use a time.": "নিজের চাহিদামতো মোডে সময় দিতে হয় না। শুধু /settings demand লিখো।",
    "Choose an Asia/Dhaka time in HH:MM format.": "ঢাকার সময় HH:MM ফরম্যাটে দাও, যেমন 19:30।",
    "Use /snooze 30m or /snooze 2h.": "/snooze 30m বা /snooze 2h লিখো।",
    "Choose a snooze from 1 minute to 7 days.": "১ মিনিট থেকে ৭ দিনের মধ্যে একটি বিরতি বেছে নাও।",
}
_PRIORITIES = {
    "Continue your current topic, or try an optional review.": "বর্তমান টপিক চালিয়ে যাও, অথবা চাইলে রিভিশন করো।",
    "Resume a topic you set aside when you feel ready.": "প্রস্তুত হলে পরে রাখা কোনো টপিক আবার ধরো।",
    "Revisit a topic or try an independent exercise.": "কোনো টপিক ঝালিয়ে নাও বা নিজে একটি অনুশীলন করো।",
}


def error_bn(value):
    return _ERRORS.get(value, "কাজটি করা যায়নি। কমান্ড ও ইনপুট দেখে আবার চেষ্টা করো। /help লিখলে নির্দেশনা পাবে।")


def priority_bn(value):
    return _PRIORITIES.get(value, "পরের কাজ দেখতে /today লিখো।")
