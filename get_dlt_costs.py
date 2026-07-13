import spacy
import argparse
from tqdm import tqdm

def introduces_discourse_referent(token):
    if token.pos_ in {"NOUN", "PROPN"}:
        return True

    # finite verbs
    if token.pos_ == "VERB":
        if token.tag_ in {"VBD", "VBP", "VBZ"}:
            return True

    if token.pos_ == "AUX":
        if token.tag_ in {"VBD", "VBP", "VBZ"}:
            return True

    return False


def discourse_referents_between(doc, i, j):
    """
    Number of discourse referents between token i and token j,
    exclusive.
    """

    left = min(i, j)
    right = max(i, j)

    count = 0
    for tok in doc[left + 1:right]:
        if introduces_discourse_referent(tok):
            count += 1

    return count

def integration_costs(doc):
    costs = [0] * len(doc)

    for tok in doc:

        # Ignore ROOT
        if tok.head == tok:
            continue

        dep = tok.i
        head = tok.head.i
        cost_loc = max(dep,head)
        cost_loc_tok = doc[cost_loc]
        if(introduces_discourse_referent(cost_loc_tok)):
          costs[cost_loc] = discourse_referents_between(doc, dep, head)
          if(cost_loc_tok.dep_ == 'relcl'): #dealing with implicit gapped objects because they are not overt in spacy.
            for tok_j in doc[:cost_loc_tok.i]:
                if((tok_j.head.i == cost_loc_tok.i) and (tok_j.dep_ == 'nsubj')): #if RC has subject
                    if(tok_j.tag_[0] != 'W'): #subject is overt
                        costs[cost_loc] += 1
        else:
          costs[cost_loc] = 0
    return costs

def analyze(sentence, spacy_model, output='print', sep='\t'):
    doc = spacy_model(sentence)
    integ = integration_costs(doc)
    store = [int(introduces_discourse_referent(tok)) for tok in doc]
    total = [integ[x] + store[x] for x in range(len(integ))]

    if(output == 'print'):
        pretty_print_str = '\n'
        pretty_print_str += sentence
        pretty_print_str += '\n'

        pretty_print_str += f"{'Wordidx':9s} {'Word':15s} {'Headidx':9s} {'Head':15s} {'Dep':12s} {'Storage':8s} {'Integration':11s} {'Total':6s}\n"

        for tok in doc:
            pretty_print_str +=  f"{tok.i:9s}{tok.text:15s}{tok.head.i:9s}{tok.head.text:15s}{tok.dep_:12s}{store[tok.i]:8d}{integ[tok.i]:11d}{total[tok.i]:6d}\n"
        return pretty_print_str
    elif(output == 'csv'):
        retstr = []
        for tok in doc:
            retstr += [f"{tok.i}{sep}{tok.text}{sep}{tok.head.i}{sep}{tok.head.text}{sep}{tok.dep_}{sep}{store[tok.i]}{sep}{integ[tok.i]}{sep}{total[tok.i]}"]
        return retstr
    

def main():
    parser = argparse.ArgumentParser(
    description="A sample script demonstrating Python's argparse module."
    )
    parser.add_argument(
        "--spacy_model", 
        type=str,
        default='en_core_web_trf',
        help="spacy model to use for dependency parsing"
    )
    parser.add_argument(
        "--demo", 
        action="store_true", 
        help="Run in demo mode on a single input sentence string provided by --input"
    )
    parser.add_argument(
        "--input", 
        type=str,
        help="Location of input sentences, separated by line, or if using the --demo flag, a single input sentence embedded in quotes"
    )

    parser.add_argument(
        "--output_type", 
        choices=['print', 'csv'], 
        default='csv',
        help="Location of input sentences, separated by line, or if using the --demo flag, a single input sentence embedded in quotes"
    )

    parser.add_argument(
        "--output", 
        type = str,
        default='output.csv',
        help="Location to write output csv file."
    )

    parser.add_argument(
        "--sep", 
        type = str,
        default='\t',
        help="column seperator for csv file."
    )


    args = parser.parse_args()
    print('Loading spacy model...')
    nlp = spacy.load(args.spacy_model)
    print('...Done!')

    if(args.demo):
        pretty_print_str = analyze(args.input, nlp, output=args.output_type, sep=args.sep)
        print(pretty_print_str)
    else:
        with open(args.input, 'r') as f:
            input_sentences = [x.strip() for x in f.readlines() if len(x.strip()) > 0]
        with open(args.output, 'w') as f:
            f.write(f"Sentence{args.sep}Wordidx{args.sep}Word{args.sep}Headidx{args.sep}Head{args.sep}Dep{args.sep}Storage{args.sep}Integration{args.sep}Total\n")
            for i, sent_i in enumerate(tqdm(input_sentences)):
                result = analyze(sent_i, nlp, output=args.output_type, sep=args.sep)
                result = '\n'.join([f'{i}{args.sep}{x}' for x in result])
                f.write(result + '\n')

if __name__ == "__main__":
    main()

