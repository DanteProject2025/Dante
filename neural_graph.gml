graph [
  directed 1
  node [
    id 0
    label "Input1_d0ea9f"
    name "Input1"
    type "input"
    meta [
    ]
    state "idle"
  ]
  node [
    id 1
    label "Input2_1cdb30"
    name "Input2"
    type "input"
    meta [
    ]
    state "idle"
  ]
  node [
    id 2
    label "Input3_ab5856"
    name "Input3"
    type "input"
    meta [
    ]
    state "idle"
  ]
  node [
    id 3
    label "Hid1_1_8bf589"
    name "Hid1_1"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 4
    label "Hid1_2_e9c715"
    name "Hid1_2"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 5
    label "Hid1_3_8447a6"
    name "Hid1_3"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 6
    label "Hid1_4_3bd047"
    name "Hid1_4"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 7
    label "Hid2_1_927b60"
    name "Hid2_1"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 8
    label "Hid2_2_07adf3"
    name "Hid2_2"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 9
    label "Hid2_3_5fe7b1"
    name "Hid2_3"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 10
    label "Hid2_4_91e475"
    name "Hid2_4"
    type "hidden"
    meta [
    ]
    state "idle"
  ]
  node [
    id 11
    label "Output1_f7cfe0"
    name "Output1"
    type "output"
    meta [
    ]
    state "idle"
  ]
  node [
    id 12
    label "Output2_e49dab"
    name "Output2"
    type "output"
    meta [
    ]
    state "idle"
  ]
  edge [
    source 0
    target 3
    event "forward"
    weight 0.87
    synapse_type "inhibitory"
  ]
  edge [
    source 0
    target 4
    event "forward"
    weight 0.56
    synapse_type "excitatory"
  ]
  edge [
    source 0
    target 5
    event "forward"
    weight 0.98
    synapse_type "inhibitory"
  ]
  edge [
    source 0
    target 6
    event "forward"
    weight 0.97
    synapse_type "excitatory"
  ]
  edge [
    source 0
    target 12
    event "skip"
    weight 0.36
    synapse_type "excitatory"
  ]
  edge [
    source 1
    target 3
    event "forward"
    weight 0.84
    synapse_type "inhibitory"
  ]
  edge [
    source 1
    target 4
    event "forward"
    weight 0.54
    synapse_type "excitatory"
  ]
  edge [
    source 1
    target 5
    event "forward"
    weight 0.72
    synapse_type "inhibitory"
  ]
  edge [
    source 1
    target 6
    event "forward"
    weight 0.87
    synapse_type "inhibitory"
  ]
  edge [
    source 1
    target 12
    event "skip"
    weight 0.41
    synapse_type "excitatory"
  ]
  edge [
    source 2
    target 3
    event "forward"
    weight 0.7
    synapse_type "inhibitory"
  ]
  edge [
    source 2
    target 4
    event "forward"
    weight 0.75
    synapse_type "excitatory"
  ]
  edge [
    source 2
    target 5
    event "forward"
    weight 0.8
    synapse_type "excitatory"
  ]
  edge [
    source 2
    target 6
    event "forward"
    weight 0.83
    synapse_type "inhibitory"
  ]
  edge [
    source 2
    target 12
    event "skip"
    weight 0.4
    synapse_type "excitatory"
  ]
  edge [
    source 3
    target 7
    event "forward"
    weight 0.43
    synapse_type "excitatory"
  ]
  edge [
    source 3
    target 8
    event "forward"
    weight 0.99
    synapse_type "inhibitory"
  ]
  edge [
    source 3
    target 9
    event "forward"
    weight 0.66
    synapse_type "excitatory"
  ]
  edge [
    source 3
    target 10
    event "forward"
    weight 0.62
    synapse_type "excitatory"
  ]
  edge [
    source 4
    target 7
    event "forward"
    weight 1.12
    synapse_type "excitatory"
  ]
  edge [
    source 4
    target 8
    event "forward"
    weight 0.82
    synapse_type "inhibitory"
  ]
  edge [
    source 4
    target 9
    event "forward"
    weight 1.12
    synapse_type "excitatory"
  ]
  edge [
    source 4
    target 10
    event "forward"
    weight 0.93
    synapse_type "excitatory"
  ]
  edge [
    source 5
    target 7
    event "forward"
    weight 0.84
    synapse_type "excitatory"
  ]
  edge [
    source 5
    target 8
    event "forward"
    weight 0.74
    synapse_type "excitatory"
  ]
  edge [
    source 5
    target 9
    event "forward"
    weight 1.02
    synapse_type "inhibitory"
  ]
  edge [
    source 5
    target 10
    event "forward"
    weight 0.64
    synapse_type "inhibitory"
  ]
  edge [
    source 6
    target 7
    event "forward"
    weight 0.96
    synapse_type "inhibitory"
  ]
  edge [
    source 6
    target 8
    event "forward"
    weight 1.02
    synapse_type "excitatory"
  ]
  edge [
    source 6
    target 9
    event "forward"
    weight 0.47
    synapse_type "excitatory"
  ]
  edge [
    source 6
    target 10
    event "forward"
    weight 1.17
    synapse_type "inhibitory"
  ]
  edge [
    source 7
    target 11
    event "forward"
    weight 0.96
    synapse_type "excitatory"
  ]
  edge [
    source 7
    target 12
    event "forward"
    weight 0.51
    synapse_type "excitatory"
  ]
  edge [
    source 7
    target 6
    event "feedback"
    weight 0.24
    synapse_type "inhibitory"
  ]
  edge [
    source 8
    target 11
    event "forward"
    weight 0.86
    synapse_type "excitatory"
  ]
  edge [
    source 8
    target 12
    event "forward"
    weight 1.44
    synapse_type "excitatory"
  ]
  edge [
    source 8
    target 5
    event "feedback"
    weight 0.21
    synapse_type "inhibitory"
  ]
  edge [
    source 9
    target 11
    event "forward"
    weight 1.35
    synapse_type "excitatory"
  ]
  edge [
    source 9
    target 12
    event "forward"
    weight 0.57
    synapse_type "excitatory"
  ]
  edge [
    source 9
    target 5
    event "feedback"
    weight 0.25
    synapse_type "inhibitory"
  ]
  edge [
    source 10
    target 11
    event "forward"
    weight 1.12
    synapse_type "excitatory"
  ]
  edge [
    source 10
    target 12
    event "forward"
    weight 0.86
    synapse_type "excitatory"
  ]
  edge [
    source 10
    target 5
    event "feedback"
    weight 0.39
    synapse_type "inhibitory"
  ]
]
