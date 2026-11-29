print("Experiment module is running.")

def calculate_midprice(bid, ask):
    return (bid + ask) / 2

def calculate_spread(bid, ask):
    if ask < bid:
        raise ValueError("Ask price cannot be lower than bid price.")

    return (ask - bid)


    
