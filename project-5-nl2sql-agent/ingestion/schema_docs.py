SCHEMA_DOCS = [

    {
        "id": "posts_questions_table",
        "text": (
            "Table: stackoverflow.posts_questions. "
            "Contains Stack Overflow questions including title, tags, score, "
            "view_count, answer_count, favorite_count, owner_user_id, "
            "creation_date and accepted_answer_id. "
            "Use for questions about question volume, popular topics, "
            "views, engagement and question activity."
        ),
    },

    {
        "id": "posts_answers_table",
        "text": (
            "Table: stackoverflow.posts_answers. "
            "Contains answers to Stack Overflow questions. "
            "Includes parent question relationships, answer score, "
            "owner user id and creation date. "
            "Use for answer activity, accepted-answer analysis and "
            "answer engagement questions."
        ),
    },

    {
        "id": "users_table",
        "text": (
            "Table: stackoverflow.users. "
            "Contains user profiles including reputation, "
            "creation_date, location, views and upvotes. "
            "Use for questions about user reputation, top contributors "
            "and user behavior."
        ),
    },

    {
        "id": "comments_table",
        "text": (
            "Table: stackoverflow.comments. "
            "Contains comments posted on questions and answers. "
            "Use for comment activity and engagement analysis."
        ),
    },

    {
        "id": "tags_table",
        "text": (
            "Table: stackoverflow.tags. "
            "Contains Stack Overflow tags and tag usage statistics. "
            "Use for tag popularity and technology trend questions."
        ),
    },

    {
        "id": "badges_table",
        "text": (
            "Table: stackoverflow.badges. "
            "Contains user badge awards and badge names. "
            "Use for achievement analysis and badge distribution questions."
        ),
    },

    {
        "id": "question_tags",
        "text": (
            "Column: tags in posts_questions. "
            "Contains technology tags assigned to a question. "
            "Use for questions about programming languages, frameworks "
            "and technology topics."
        ),
    },

    {
        "id": "question_score",
        "text": (
            "Column: score in posts_questions. "
            "Represents community voting score for a question. "
            "Use for popularity and quality analysis."
        ),
    },

    {
        "id": "question_views",
        "text": (
            "Column: view_count in posts_questions. "
            "Represents total question views. "
            "Use for popularity and engagement metrics."
        ),
    },

    {
        "id": "accepted_answer",
        "text": (
            "Column: accepted_answer_id in posts_questions. "
            "References the accepted answer for a question. "
            "Use when linking questions to accepted answers."
        ),
    },

    {
        "id": "answer_parent",
        "text": (
            "Column: parent_id in posts_answers. "
            "References the question that an answer belongs to. "
            "Use for joins between questions and answers."
        ),
    },

    {
        "id": "user_reputation",
        "text": (
            "Column: reputation in users. "
            "Measures community trust and contribution quality. "
            "Use for top-user and reputation analysis."
        ),
    },

    {
        "id": "badge_name",
        "text": (
            "Column: name in badges. "
            "Badge awarded to a user. "
            "Use for badge and achievement analysis."
        ),
    },

    {
    "id": "badges_user_id",
    "text": (
        "Column: user_id in badges. "
        "References the Stack Overflow user who received the badge. "
        "Use for counting badges by user and joining badges with users."
    ),
},

{
    "id": "comments_creation_date",
    "text": (
        "Column: creation_date in comments. "
        "Records when a comment was created. "
        "Use for recent comment activity and comment trend analysis."
    ),
},

{
    "id": "comments_user_id",
    "text": (
        "Column: user_id in comments. "
        "Identifies the user who created a comment. "
        "Use for user engagement analysis."
    ),
},

]