Expense Splitter
================

#First The the input rupees is converted to paise to prevent any float precision error

#Second We take the list of expenses (+ve owed and -ve for debt) and split the expenses in 2 parts (`exact` and `weight`) as required

#Third We define, two lists `debtors` and `creditors` we push the balance from #Second if less than 0 to `debtors` and greater than 0 to `creditors` using Greedy algorithm, the greedy choice is: always pair the person who owes the most (largest debtor) with the person who is owed the most (largest creditor). 