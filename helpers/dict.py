import shlex
import socket

import helpers.logger as logger

class DictException(Exception):
    pass


def basic_parse(line):
    line_tokens = line.split(" ", 1)
    status_code_token = line_tokens[0]
    if (
        len(status_code_token) == 3
        and status_code_token.isdigit()
        and all("0" <= c <= "9" for c in status_code_token)
    ):
        code = int(status_code_token)
        if 100 <= code <= 599:
            # Valid code
            return {"status_code": code, "message": line_tokens[1], "raw": line}


def count_parse(line):
    basic_output = basic_parse(line)
    line_tokens = basic_output["message"].split(" ", 1)
    count_token = line_tokens[0]
    output = basic_output.copy()
    if count_token.isdigit() and all("0" <= c <= "9" for c in count_token):
        output.update({"message": line_tokens[1], "count": int(count_token)})
        return output
    return basic_parse(line)
    


def entry_parse(line):
    """
    Parses DICT list entries such as:
      - dict name           -> ('dict', 'name')
      - dict "the name"     -> ('dict', 'the name')
      - "dict" "the name"   -> ('dict', 'the name')
    """
    parts = shlex.split(line)
    if len(parts) < 2:
        raise ValueError("Invalid DICT entry line: " + repr(line))

    # Return the first token as the key/db and the second (or remainder) as the value/name
    return {"name": parts[0], "description": parts[1]}


def defline_parse(line):
    """
    Parses DICT definition line entries such as:
      - word dict name
      - word dict "the name"
      - "the word" "dict" "the name"
    """
    parts = shlex.split(line)
    if len(parts) < 3:
        raise ValueError("Invalid DICT entry line: " + repr(line))

    # Return the first token as the key/db and the second (or remainder) as the value/name
    return {"word": parts[0], "db_name": parts[1], "db_description": parts[2]}


class DictConnection:
    def __init__(self):
        self.socket_file = None
        self.socket_obj = None
        self.connected = False
        self.__onconnect__ = lambda: None
        self.__onbanner__ = lambda banner: None
        self.__ondisconnect__ = lambda: None
        self.__onerror__ = lambda e: None
        self.__onlistline__ = lambda line: None
        self.__onshowdb__ = lambda count: None
        self.__onshowstrat__ = lambda count: None
        self.__onmatch__ = lambda count: None

    def connect(self, host, port=2628):
        if self.connected:
            raise DictException(
                "Already connected. Run .disconnect() or .quit() first."
            )
        self.host = host
        self.port = port
        self.socket_obj = socket.create_connection((host, port), timeout=10)
        logger.info('Connecting to ' + host + ':' + str(port))
        self.__onconnect__()
        self.connected = True
        self.socket_file = self.socket_obj.makefile(
            "r", encoding="utf-8", newline="\r\n"
        )

        line = self.socket_file.readline().rstrip("\r\n")
        self.__onbanner__(line)
        logger.info('[' + host + ':' + str(port) + '] < ' + line)
        return basic_parse(line)

    def client(self, client_id):
        self.writeln('CLIENT "' + client_id + '"')
        line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + line)

        return basic_parse(line)

    def show_databases(self):
        self.writeln("SHOW DB")
        first_line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)
        first_parse = count_parse(first_line)

        if first_parse["status_code"] == 500 or first_parse["status_code"] == 501:
            self.writeln("SHOW DATABASES")
            first_line = self.socket_file.readline().rstrip("\r\n")
            logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)
            first_parse = count_parse(first_line)

        entries = []
        output = {}

        output.update({"first_line": first_parse})
        if first_parse["status_code"] == 110:
            self.__onshowdb__(first_parse["count"])
            while True:
                current_line = self.socket_file.readline().rstrip("\r\n")
                if current_line == ".":
                    break
                self.__onlistline__(current_line)
                logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)

                entry = entry_parse(current_line)
                entries.append(entry)
            output.update({"databases": entries})
            last_line = self.socket_file.readline().rstrip("\r\n")
            last_parse = basic_parse(last_line)
            output.update({"last_line": last_parse})

        return output

    def show_strategies(self):
        self.writeln("SHOW STRAT")
        first_line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)
        first_parse = count_parse(first_line)

        if first_parse["status_code"] == 500 or first_parse["status_code"] == 501:
            self.writeln("SHOW STRATEGIES")
            first_line = self.socket_file.readline().rstrip("\r\n")
            first_parse = count_parse(first_line)

        entries = []
        output = {}

        output.update({"first_line": first_parse})
        if first_parse["status_code"] == 111:
            self.__onshowstrat__(first_parse["count"])
            while True:
                current_line = self.socket_file.readline().rstrip("\r\n")
                if current_line == ".":
                    break
                self.__onlistline__(current_line)
                logger.info('[' + self.host + ':' + str(self.port) + '] < ' + current_line)
                entry = entry_parse(current_line)
                entries.append(entry)
            output.update({"strategies": entries})
            last_line = self.socket_file.readline().rstrip("\r\n")
            logger.info('[' + self.host + ':' + str(self.port) + '] < ' + last_line)

            last_parse = basic_parse(last_line)
            output.update({"last_line": last_parse})

        return output

    def define(self, word, database="*"):
        self.writeln("DEFINE " + '"' + database + '" "' + word + '"')
        first_line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)

        first_parse = basic_parse(first_line)

        definitions = []
        output = {}

        output.update({"first_line": first_parse})

        if first_parse["status_code"] == 150:
            first_parse = count_parse(first_line)
            output.update({"def_count": first_parse["count"]})
            while True:
                definition = {}
                current_line = self.socket_file.readline().rstrip("\r\n")
                logger.info('[' + self.host + ':' + str(self.port) + '] < ' + current_line)
                current_parse = basic_parse(current_line)
                if current_parse["status_code"] == 151:
                    definition.update(current_parse)
                    definition.update(defline_parse(current_parse["message"]))
                    def_text = ""
                    while True:
                        def_line = self.socket_file.readline().rstrip("\r\n")
                        if def_line == ".":
                            break
                        if def_line.startswith('..'):
                            def_line = def_line[1:]
                        def_text = def_text + def_line + "\r\n"
                    definition.update({"def_text": def_text})
                else:
                    output.update({"last_line": current_parse})
                    break
                definitions.append(definition)
                output.update({"definitions": definitions})
        return output

    def match(self, word, database="!", strategy="."):
        self.writeln("MATCH " + '"' + database + '" "' + strategy + '" "' + word + '"')
        first_line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)
        first_parse = count_parse(first_line)

        entries = []
        output = {}

        output.update({"first_line": first_parse})
        if first_parse["status_code"] == 152:
            self.__onmatch__(first_parse["count"])
            while True:
                current_line = self.socket_file.readline().rstrip("\r\n")
                if current_line == ".":
                    break
                self.__onlistline__(current_line)
                logger.info('[' + self.host + ':' + str(self.port) + '] < ' + first_line)
                entry = entry_parse(current_line)
                entries.append(
                    {"dictionary": entry["name"], "word": entry["description"]}
                )
            output.update({"matches": entries})
            last_line = self.socket_file.readline().rstrip("\r\n")
            logger.info('[' + self.host + ':' + str(self.port) + '] < ' + last_line)
            last_parse = basic_parse(last_line)
            output.update({"last_line": last_parse})

        return output

    # ====

    def onconnect(self, cb):
        self.__onconnect__ = cb
    def onbanner(self, cb):
        self.__onbanner__ = cb
    def ondisconnect(self, cb):
        self.__ondisconnect__ = cb
    def onerror(self, cb):
        self.__onerror__ = cb
    def onlistline(self, cb):
        self.__onlistline__ = cb
    def onshowdb(self, cb):
        self.__onshowdb__ = cb
    def onshowstrat(self, cb):
        self.__onshowstrat__ = cb
    def onmatch(self, cb):
        self.__onmatch__ = cb

    # ====

    def write(self, input):
        self.socket_obj.sendall(input.encode("utf-8"))

    def writeln(self, input):
        host_and_port = self.host + ':' + str(self.port)
        line = input + "\r\n"
        logger.info('[' + host_and_port + '] ' + '> ' + input)
        self.write(line)

    def quit(self):
        self.writeln("QUIT")
        line = self.socket_file.readline().rstrip("\r\n")
        logger.info('[' + self.host + ':' + str(self.port) + '] < ' + line)
        self.disconnect()
        self.connected = False
        return basic_parse(line)

    def disconnect(self):
        try:
            self.socket_obj.shutdown(socket.SHUT_WR)
        except Exception:
            pass

    def destroy(self):
        try:
            self.socket_obj.close()
        except Exception:
            pass
