def create_splitted_lines(text, font, max_width):
    splitted_words = text.split(' ')
    rendered_lines = []
    line_buffer = ""
    for word in splitted_words:
        test_line = line_buffer + word + " "
        if font.size(test_line)[0] < max_width:
            line_buffer = test_line
        else:
            rendered_lines.append(line_buffer)
            line_buffer = word + " "
    if line_buffer:
        rendered_lines.append(line_buffer)
    return rendered_lines