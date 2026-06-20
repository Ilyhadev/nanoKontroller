FROM ros:jazzy-ros-base

SHELL ["/bin/bash", "-c"]

RUN apt-get update && apt-get install -y --no-install-recommends \
    alsa-utils \
    build-essential \
    git \
    libasound2-dev \
    openssh-client \
    python3-colcon-common-extensions \
    python3-pip \
    python3-rosdep \
    python3-venv \
    ros-${ROS_DISTRO}-demo-nodes-py \
    zsh \
    && rm -rf /var/lib/apt/lists/*

ENV VIRTUAL_ENV=/opt/nanoKontroller-venv
RUN python3 -m venv --system-site-packages ${VIRTUAL_ENV}
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

WORKDIR /workspaces/nanoKontroller

COPY requirements.txt /tmp/nanoKontroller-requirements.txt
RUN python -m pip install -r /tmp/nanoKontroller-requirements.txt

RUN { \
    echo 'source /opt/ros/${ROS_DISTRO}/setup.bash'; \
    echo 'source /opt/nanoKontroller-venv/bin/activate'; \
    echo 'if [ -f /workspaces/nanoKontroller/ros2_ws/install/setup.bash ]; then source /workspaces/nanoKontroller/ros2_ws/install/setup.bash; fi'; \
  } >> /home/ubuntu/.bashrc

RUN { \
    echo '# ROS 2 + project environment'; \
    echo 'source /opt/ros/${ROS_DISTRO}/setup.zsh'; \
    echo ''; \
    echo '# Activate the Python venv without stacking prompt prefixes.'; \
    echo 'export VIRTUAL_ENV_DISABLE_PROMPT=1'; \
    echo 'source /opt/nanoKontroller-venv/bin/activate'; \
    echo ''; \
    echo 'if [ -f /workspaces/nanoKontroller/ros2_ws/install/setup.zsh ]; then'; \
    echo '  source /workspaces/nanoKontroller/ros2_ws/install/setup.zsh'; \
    echo 'fi'; \
    echo ''; \
    echo '# History search: type a prefix, then use Up/PageUp or Down/PageDown.'; \
    echo 'HISTFILE=${HISTFILE:-~/.zsh_history}'; \
    echo 'HISTSIZE=10000'; \
    echo 'SAVEHIST=10000'; \
    echo 'setopt append_history share_history hist_ignore_dups'; \
    echo ''; \
    echo 'for keymap in emacs viins; do'; \
    echo '  bindkey -M $keymap "\e[A" history-beginning-search-backward'; \
    echo '  bindkey -M $keymap "\eOA" history-beginning-search-backward'; \
    echo '  bindkey -M $keymap "\e[B" history-beginning-search-forward'; \
    echo '  bindkey -M $keymap "\eOB" history-beginning-search-forward'; \
    echo '  bindkey -M $keymap "\e[5~" history-beginning-search-backward'; \
    echo '  bindkey -M $keymap "\e[6~" history-beginning-search-forward'; \
    echo 'done'; \
    echo ''; \
    echo "PROMPT='(nanoKontroller-venv) %n@%m:%~%# '"; \
  } > /home/ubuntu/.zshrc

RUN chown ubuntu:ubuntu /home/ubuntu/.bashrc /home/ubuntu/.zshrc
