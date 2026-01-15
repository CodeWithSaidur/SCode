let todos = [];

const addTodo = (todo) => {
    todos = [...todos, { ...todo, id: Date.now(), completed: false }];
};
