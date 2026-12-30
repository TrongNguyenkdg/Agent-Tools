# Recommender Systems

## Slide 1

KdG
Recommender Systems

## Slide 2

Learning Outcomes
Outcome Student can…
Frame the problem explain what a recommender system predicts/ranks and identify users, items and interactions
Distinguish approaches explain the difference between popularity-based, content-based and collaborative filtering
Apply an algorithm generate a recommendation using similarity between users/items
Evaluate explain why train/test accuracy alone is not enough and interpret a basic recommender metric
Reason about limitations identify cold start, popularity bias and feedback loops in a recommendation scenario

## Slide 3

1. What are Recommender Systems
2. Multiple ways to recommend
3. Evaluation
4. Limitations
5. Assignment

## Slide 4

What are Recommender Systems?

## Slide 5

What are Recommender Systems
You work for a company called “Streamify”
One of your users Karen has watched and rated:
The Matrix ★★★★★
Dune ★★★★★
Shrek ★★★
Mamma Mia ★
You have 50,000 other users and 10,000 movies
Which movie should Streamify show Karen next?

## Slide 6

What are Recommender Systems
Definition
Systems that select or rank items that are likely to be relevant to a user or context (shopping items, videos, songs, news
articles, blogs, course recommendations, ...)
The things that can be recommended are called items'
Frequently Bought Together
Total price: $83.09
Add both to Cert
Add bothto LUuet
$50.50
The Pragn
Public Playlist
DailyMix1
NETFLIX
TV Shows
Movies
Recently Added
MyList
Customers Who Bought This Item Also Bought
STRANGER
SERIES
The Killers, Red Hot Chili Peppers, Muse and more
THINGS
When a young boy vanishes, a small town uncover
Q
Custom order
a mystery involving secret experiments, terrifying
supernatural forces and a strange little girl.
$36.00
$28.70
832.59
820.70
$40.74
Album
Play
+ My List
$66.32 vPrin
$17.09√Prime
Runaways
Music video - The Killers
Battle Born
4:04
Popular on Netflix
Music video - Red Hot Chili Peppers
Dark Necessities
The Getaway
5:02
RAISING DION
New Born
Music video · Muse
Origin of Symmetry
6:03
GROWING
About A Girl
Nirvana
Bleach
2:48
Everything In Its Right Place
Radiohead
KidA
4:11
Basket Case
Music video - Green Day
Dookie
3:02

## Slide 7

What are Recommender Systems
Users interact with Items (Users x Items → Interactions)
We can recommend items based on previous user/item interactions
(Cfr. Association rule mining Y1)
It’s a data problem
User Item Interaction
Alice Dune ★★★★★
Bob Barbie ★★★★
Alice Matrix ★★★★★
Charlie Dune clicked
Bob Matrix ignored

## Slide 8

What are Recommender Systems
Interactions can be:
• Explicit
Rating
Likes
…
Requires extra effort from user
• Implicit
Buying behavior
Frequency of visiting a page
Watch history
…
Requires no extra effort
Input: Interactions

## Slide 9

What are Recommender Systems
Recommender Systems don’t solve the same ‘decision problem’ as conventional ML
We don’t usually care about one predicted class
We’ll often rank items based on an assigned score
These scores can be calculated in multiple ways
COMMON FLOW: user + candidate items → score each item → rank items → show top K
It’s a ranking problem

## Slide 10

What are Recommender Systems
It’s a ranking problem
Karen
Candidate items
Arrival • Barbie • Shrek
John Wick • Mamma Mia • Blade Runner
score
sort
Top-K
Ranked list
1. Arrival
2. Blade Runner
3. Barbie
Not: “What is the one correct item?” → Better: “Which items should be ranked highest?”

## Slide 11

Multiple ways to recommend

## Slide 12

Multiple ways to recommend: Popularity-based
Simple way to score items
Not personalized
Recommend generally popular items → Good baseline
Example: score(movie) = number_of_views
Multiple approaches
• Items that many users interacted with
• Items that get a high total rating
• Combination of rating and high interaction
• …
Risks:
• Limited set of same popular items keeps being recommended
• Your taste isn’t necessarily the same as the general public
Recommend what everybody likes
Popular movies
Recommend to
user

## Slide 13

Multiple ways to recommend: Popularity-based
Recommend what everybody likes
Top-3 for everyone
1. Dune 2. Barbie 3. The Matrix
Useful baseline but not personalized!
A sophisticated model should beat a simple baseline.
Movie Views
Dune 12,800
Barbie 11,950
The Matrix 8,340
Arrival 4,120
Mamma Mia 3,890

## Slide 14

Multiple ways to recommend: Personalized recommendations
Personalize customer experience to:
Reduce user effort spent searching
Keep customers ‘happy’ and engaged
Sell more products/items
Two major systems:
Let’s make it more personalized
Watched by user
Similar Movies
Based on properties
Recommend to user
Watched by both users
Similar users
Recommend to user
Watched by user
Content–Based Filtering
Collaborative Filtering

## Slide 15

Multiple ways to recommend: Personalized recommendations
We want to calculate similarity between items/users
→ Often represented as vectors
→So, question becomes: “How close are two vectors to each other?”
Which movie is closer to Dune?
Intermezzo: Similarity
Dune
[1, 0, 1, 0, 0]
Arrival
[1, 0, 1, 0, 0]
Mamma Mia
[0, 0, 0, 1, 1]
closer match
different signals
Genre Sci-Fi Action Drama Romance Comedy
Meaning 1=yes 0=no 1=yes 0=no 0=no

## Slide 16

Multiple ways to recommend: Personalized recommendations
Multiple similarity measures exist
Common choices
- Cosine similarity
- Pearson correlation
- Euclidean distance
- Dot product
- …
Intermezzo: Similarity
𝒄𝒐𝒔𝒊𝒏𝒆𝒔𝒊𝒎𝒊𝒍𝒂𝒓𝒊𝒕𝒚(𝑨, 𝑩) = 𝑨· 𝑩
𝑨 · 𝑩
Interpretation
0 1
different very similar/same
Dune
[1, 0, 1, 0, 0]
Arrival
[1, 0, 1, 0, 0]
Mamma Mia
[0, 0, 0, 1, 1]
Dune
[1, 0, 1, 0, 0]
Dune
[1, 0, 1, 0, 0]
Blade Runner
[1, 1, 1, 0, 0]
0.82

## Slide 17

Multiple ways to recommend: Content-based
Idea: We often want more … of the same
Show users items similar to those they have shown interest in
Example Streamify:
Karen likes/watches “Dune”
Features of “Dune”: “science fiction, space, drama, Villeneuve”
Recommend movies with similar features to Karen
Or on Youtube:
User watches/likes a video on Youtube
Recommend similar videos based on features of first video
Recommend similar items to liked ones
Watched by user
Similar Movies
Based on properties
Recommend to user

## Slide 18

Multiple ways to recommend: Content-based
Recommend similar items to liked ones
Movie Sci-Fi Action Drama Romance Comedy
The Matrix 1 1 0 0 0
Dune 1 0 1 0 0
Arrival 1 0 1 0 0
Blade Runner 2049 1 1 1 0 0
Mamma Mia 0 0 0 1 1
Barbie 0 0 1 0 1
Question: if Karen liked The Matrix and Dune, which
unseen movie should rank highest?

## Slide 19

Multiple ways to recommend: Content-based
Recommend similar items to liked ones
Movie Sci-Fi Action Drama Romance Comedy
The Matrix 1 1 0 0 0
Dune 1 0 1 0 0
Let’s create a preference profile
The Matrix [1, 1, 0, 0, 0]
Dune [1, 0, 1, 0, 0]
+
Average profile(Karen) [1, 0.5, 0.5, 0, 0]
Feature Sci-Fi Action Drama Romance Comedy
Karen profile 1 0.5 0.5 0 0
A zero here means “no evidence yet”, not necessarily “dislikes”

## Slide 20

Compare profile of Karen with movies she hasn’t watched yet with cosine similarity
Multiple ways to recommend: Content-based
Recommend similar items to liked ones
Feature Sci-Fi Action Drama Romance Comedy Similarity
w/ Karen
Karen profile 1 0.5 0.5 0 0 1
Arrival 1 0 1 0 0 0.87
Blade Runner 2049
1 1 1 0 0 0.94
Mamma Mia 0 0 0 1 1 0
Barbie 0 0 1 0 1 0.29
Recommended ranking: 1. Blade Runner 2049 2. Arrival 3. Barbie 4. Mamma Mia

## Slide 21

Multiple ways to recommend: Content-based
Recommend similar items to liked ones
If Karen has only watched Sci-Fi, can this system discover that Karen might like comedy?
Strengths
• Can explain recommendations with features • Can work for new items if features are known • Does not need behaviour from other users
Weaknesses
• Needs good item features • Can over-specialize • Harder to discover unexpected cross-taste patterns

## Slide 22

Multiple ways to recommend: Content-based
You work for a music-streaming platform. For each user you know which songs they listened to and which songs they liked.
For each song you also know:
Emma has liked song A and C
Create Emma’s content profile (using an average) and determine which unheard song is most similar using cosine similarity
Exercise
Song Pop Rock Electronic Acoustic
A 1 0 1 0
B 1 0 0 1
C 0 1 1 0
D 0 1 0 1
E 0 0 1 1

## Slide 23

Multiple ways to recommend: Collaborative filtering
Recommend using patterns in user-item interactions
Two classical approaches we cover:
User-based: Find similar users
Recommend what similar people to you watch
Item-based: Find items treated similarly
Recommend items that are treated similarly to how you treat them
…
Recommend items using user-item interactions
Watched by both users
Similar users
Recommend to user
Watched by user

## Slide 24

Multiple ways to recommend: Collaborative filtering
A user-item interaction example
Matrix Dune Barbie Shrek Arrival Mamma Mia
Karen 5 5 ? 5 ? 1
Bob 5 4 1 2 5 2
Sam 1 1 5 1 1 ?
Chloe 4 5 1 2 5 ?
Users and the rating they gave each movie
Rows = user profiles Columns = item profiles ? = unknown rating

## Slide 25

Multiple ways to recommend: Collaborative filtering
User-Based Collaborative Filtering: Find people similar to Karen
Matrix Dune Barbie Shrek Arrival Mamma Mia
Karen 5 5 ? 5 ? 1
Bob 5 4 1 2 5 2
Sam 1 1 5 1 1 ?
Chloe 4 5 1 2 5 ?
Question: Who is closest to Karen? → Compare rows
If we can use cosine similarity to calculate similarity between users
We only include movies that both users have rated
Karen vs. Bob → 0.934 Karen vs. Sam → 1 (!?) Karen vs. Chloe → 0.947
Sam is clearly different from Karen (opposite ratings), but cosine similarity is 1!?
For 1-5 rating scales, cosine similarity can be misleading when capturing similarity
→Other ones could be used (e.g., Average rating difference between users, mean-centering, Pearson corr, …)
→Try it! (You already know the formula)
→Predict what rating Karen would give Barbie and Arrival based on the average of the closest neighbors

## Slide 26

Multiple ways to recommend: Collaborative filtering
User-Based Collaborative Filtering: Find people similar to Karen
Represent each user
rating / interaction vector
Measure similarity
Karen compared with other users
Find neighbours
most similar users
Recommend
items neighbours liked
Compare rows. Use similar users to fill unknown items.
Main question: “Who behaves like this user?”

## Slide 27

Multiple ways to recommend: Collaborative filtering
Item-Based Collaborative Filtering: Find items treated like Barbie
Matrix Dune Barbie Shrek Arrival Mamma Mia
Karen 5 5 ? 5 ? 1
Bob 5 4 1 2 5 2
Sam 1 1 5 1 1 ?
Chloe 4 5 1 2 5 ?
Question: Which items behave like Barbie? → Compare columns
We can use the same approach as before but now calculate similarity between columns instead of rows
Based on ratings of users, determine how similar items/movies are treated to the ones Karen has already seen
Predict what Karen would rate an unseen movie based on that
Let’s do it for Barbie with average rating difference:
Barbie vs. Matrix → 3.67 Barbie vs. Dune → 3.67 Barbie vs. Shrek → 2 Barbie vs. Mamma Mia → 1
Then we could say: “Shrek and Mamma Mia are most similar, so we use Karen’s average rating of these 2 for our prediction”
→Predicts Barbie to have 3
(Note: This is a very simplistic approach, it would be more sophisticated in practice)

## Slide 28

Multiple ways to recommend: Collaborative filtering
Item-Based Collaborative Filtering: When are two items similar
Matrix Dune Barbie Shrek Arrival Mamma Mia
Karen 5 5 ? 5 ? 1
Bob 5 4 1 2 5 2
Sam 1 1 5 1 1 ?
Chloe 4 5 1 2 5 ?
Question: Which items behave like Barbie? → Compare columns
Intuition:
Matrix: [5, 1, 4] →high, low, high Dune: [4, 1, 5] →high, low, high Barbie: [1, 5, 1] →low, high, low
Matrix and Dune have a similar user-rating pattern Barbie has a very different pattern. In item-based CF, users become the features of an item

## Slide 29

Multiple ways to recommend: Collaborative filtering
Item-Based Collaborative Filtering: Another example
User Coffee machine Coffee beans Laptop sleeve
Alice x x
Bob x x
Charlie x x
David x
Which item is most similar to the coffee machine based on user behavior?
So coffee machine and coffee beans are similar not because their product features are similar,
but because the same users interact with them

## Slide 30

Multiple ways to recommend: Collaborative filtering
Item-Based Collaborative Filtering: Find items treated like Barbie
Represent each item
column of user interactions
Measure similarity
Barbie compared with other items
Find similar items
items with similar user patterns
Recommend
similar unseen items
Compare columns. Use similar items to rank unseen items.
Main question: “Which items do users treat similarly?”

## Slide 31

Multiple ways to recommend: Collaborative filtering
Item-Based Collaborative similarity vs. Content-based similarity
Content-based similarity
Dune is similar to Arrival because their features are similar.
Example evidence: Sci-Fi = 1 Drama = 1 Romance = 0
Item-based collaborative similarity
Dune is similar to Arrival because users treat them similarly.
Example evidence: Bob rates both high Sam rates both low Chloe rates both high
Content-based: “they are similar” - Item-based CF: “people treat them similarly”

## Slide 32

Multiple ways to recommend: Collaborative filtering
Back to the music streaming service (the numbers indicate the rating each user gave to a song (A,B,C,D,E))
Which user appears most similar to Emma?
• What do you notice when calculating cosine similarity between different users? Is it a suitable metric?
• Based on these neighbors, which unseen song would you expect to be a good recommendation?
A brand-new song F enters the catalogue. Nobody has listened to it yet, but its genre features are known.
• Which approach can already recommend F? Why?
Exercise
User A B C D E
Emma 5 ? 5 ? ?
Noah 5 2 4 1 5
Liam 1 5 1 5 2
Sofia 4 1 5 2 4

## Slide 33

Multiple ways to recommend: Collaborative filtering
Strategy Main evidence Question Typical output
Popularity Global counts What is popular? Same ranking for many
users
Content-based Item-features What matches this user
profile?
Similar items by features
User-based CF User rows Who behaves like this
user?
Neighbors' liked items
Item-based CF Item columns Which items are treated
alike
Similar unseen items
The strategies so far
The most important question here is not “calculate”, but “what is being compared?”

## Slide 34

Multiple ways to recommend: In practice
Real systems often combine several signals rather than choosing exactly one
In practice: hybrid recommenders
Popularity Content Collaborative Context Business rules + + + +
Final ranking
Top-K
Possible Reranking

## Slide 35

Multiple ways to recommend: Modern-day
Modern systems contain thousands/millions of items to possibly recommend
1. Generate smaller candidate sets
• Popularity, content-based, trending/context
• More sophisticated: Matrix factorization, embeddings, two-tower models, …
2. Score and rank items using multiple signals
• Classical approaches
• Machine learning approaches (gradient boosting, deep learning, ….)
3. Possibly re-rank
• Diversity, freshness, business rules, recent user feedback, …
Modern Recommender Systems

## Slide 36

Multiple ways to recommend: Modern-day
Modern Recommender Systems: Two Tower Model
similarity
user
item
embedding
embedding
DNN
DNN
feature embedding
feature embedding
User features
Item features

## Slide 37

Evaluating Recommender Systems

## Slide 38

Evaluating Recommender Systems
Offline evaluation
• Historical data
• Similar to conventional ML evaluation
• Train/test split
Usually: Train on past and evaluate on later interactions
Online evaluation
• A/B Testing
User studies
• Qualitative feedback
Evaluation Types

## Slide 39

Evaluating Recommender Systems
Precision@K and Recall@K
• Example: Precision/Recall @6
You recommend a top 6 items to a user
User only interacts with/uses/buys/… 4 of them
Precision@6 = 4/6 = 67%
User interacts with/uses/buys/.. 10 items in total
Recall@6 = 4/10 = 40%
Can also be combined into an F1-Score@K
Precision@K
Of the K recommended items, how many were relevant (e.g., rating > 4)?
Precision@3 = relevant in top 3 / 3
Recall@K
Of all relevant items, how many did we retrieve?
Recall@3 = relevant in top 3 / all relevant

## Slide 40

Precision@K ignores order inside the top K
Average Precision (AP) rewards putting hits earlier
If you average AP over M users → Mean Average Precision (MAP)
Evaluating Recommender Systems
Average-precision@K (AP)
Rank Recommended Item
Relevant? Precision at hit
1 Arrival Yes P@1 = 1 / 1 = 1.00
2 Barbie No -
3 Blade runner Yes P@3 = 2 / 3 = 0.67
4 John Wick No -
5 Dune Yes P@5 = 3 / 5 = 0.60
AP@5 = (1.00 + 0.67 + 0.60) / 3 AP@5 = 0.76
𝐴𝑃@𝐾= 1
𝑁∗
𝑘=1
𝐾
𝑃𝑟𝑒𝑐𝑖𝑠𝑖𝑜𝑛𝑘∗𝑟𝑒𝑙(𝑘)
N: Total nr. of relevant items, Precision(k): precision@K, rel(k) =1 if item@k is relevant

## Slide 41

Evaluating Recommender Systems
A recommender generates five movies for a user.
The user eventually considers these three movies relevant:
B, D and F
Two models produce:
Calculate for both models Precision@5 and Recall@5
Do Precision@5 and Recall@5 distinguish between these two models? Which metric does? Calculate it
Exercise
Rank Model A Model B
1 B A
2 A C
3 D B
4 C D
5 F F

## Slide 42

Evaluating Recommender Systems
Assume there are 10 relevant items in total, what do you notice?
Interpreting Metrics
K Relevant in top K Precision@K Recall@K Max possible Recall@K
3 3 1.00 0.30 0.30
6 5 0.83 0.50 0.60
10 7 0.70 0.70 1.00
20 9 0.45 0.90 1.00
There is no universally “good” Precision@K or Recall@K
• Choose K based on the application. How many recommendations will the user actually see
• Compare systems at same K. Is the new model better than the baseline?
• Look at multiple values of K. Small K tells us about the very top, larger K about broader coverage
• Remember the ceiling. If K < number of relevant items, Recall@K cannot reach 1, that’s ok ☺

## Slide 43

Evaluating Recommender Systems
Beyond basic metrics
Good recommendations are more than accurate
Diversity
Do the recommendations cover different kinds of items?
Example: not five nearly identical superhero movies.
Novelty
Does the user learn about something they did not already know?
Example: not the most obvious blockbuster.
Serendipity
Is the recommendation both surprising and useful?
Example: an unexpected film the user loves.
A recommender can be statistically “right” and still feel useless.

## Slide 44

Limitations

## Slide 45

Limitations
Three recurring problems
Cold start
New user: no history. New item: no interactions.
What can the system use instead?
Popularity bias
Popular items get more exposure. More exposure gives more data. More data can make them even more visible.
Feedback loop
Recommendations change behaviour. Behaviour becomes data. Data trains the next recommendations.
The model learns from a world it partly created

## Slide 46

Design Challenge
A college wants to recommend elective courses to students
Choose one strategy. Explain the data you need, one benefit and one risk.
Available Data Examples
Student history courses taken, grades, failed/passed
Course content topic tags, programme, prerequisites
Behaviour course page views, wishlists, enrolment

## Slide 47

Exercise
A webshop recommends the five globally most purchased products to every visitor. A developer proposes collaborative
filtering instead.
1. What additional data would you need?
2. Why could collaborative filtering outperform popularity?
3. What problem appears for a completely new user?
4. How would you evaluate whether the new recommender is better

## Slide 48

Let’s practice
Find the example notebook on Canvas
There is also a portfolio exercise for this part! Don’t forget it!
